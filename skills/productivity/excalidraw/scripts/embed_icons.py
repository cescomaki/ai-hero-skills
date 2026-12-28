"""Embed icons into the ``files`` block of an Excalidraw diagram.

Every ``image`` element refers to an icon through its ``fileId``:

* ``prefix__name`` is an Iconify icon (``logos__python`` is ``logos:python``). The colon is
  replaced because a colon in a ``fileId`` breaks the export and renders a blank canvas.
* ``local__name`` is a file called ``name.svg`` or ``name.png`` anywhere below the folder in
  the ``EXCALIDRAW_ICONS_PATH`` setting.
* An id that already has an entry in ``files`` is kept as it is.

The renderer is offline for icons: this script is the only place that uses the network,
and only for ``api.iconify.design``. Nothing is written if one icon fails.

Usage (from the repository root)::

    python skills/productivity/excalidraw/scripts/embed_icons.py <name>.excalidraw
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import struct
import sys
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path

ICONIFY_HOST = "https://api.iconify.design"
ICON_HEIGHT = 64
MAX_ICON_BYTES = 1_000_000
TIMEOUT_SECONDS = 20
USER_AGENT = "ai-hero-skills-embed-icons/1.0"
DEFAULT_COLOR = "#1e3a5f"
ICONS_PATH_VARIABLE = "EXCALIDRAW_ICONS_PATH"
LOCAL_PREFIX = "local__"
CREATED_STAMP = 1700000000000
_ICONIFY_PART = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_LOCAL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
_LOCAL_SUFFIXES = {".svg": "image/svg+xml", ".png": "image/png"}

Fetcher = Callable[[str, str], bytes]


class EmbedError(Exception):
    """Raised when icons cannot be embedded."""


def resolve_icons_dir(env_file: Path) -> Path | None:
    """Find the local icon folder.

    The process environment wins over the ``.env`` file. Only the one setting is read from
    the file; no other value in it is looked at.

    Args:
        env_file: Path of the optional ``.env`` file.

    Returns:
        The configured folder, or None if the setting is absent.
    """
    value = os.environ.get(ICONS_PATH_VARIABLE)
    if not value and env_file.is_file():
        pattern = re.compile(rf"\s*{ICONS_PATH_VARIABLE}\s*=\s*(.+?)\s*$")
        for line in env_file.read_text(encoding="utf-8").splitlines():
            match = pattern.fullmatch(line)
            if match:
                value = match.group(1).strip("\"'")
    return Path(value) if value else None


def fetch_iconify(icon: str, color: str) -> bytes:
    """Download one icon as SVG from the Iconify API.

    Args:
        icon: Icon id in the form ``prefix:name``.
        color: Colour for monochrome icons; multicolour logos keep their own colours.

    Returns:
        The raw response body.

    Raises:
        EmbedError: If the API cannot be reached.
    """
    prefix, name = icon.split(":", 1)
    query = urllib.parse.urlencode({"height": ICON_HEIGHT, "color": color})
    url = f"{ICONIFY_HOST}/{prefix}/{name}.svg?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 - fixed https host
            return response.read(MAX_ICON_BYTES)
    except OSError as error:
        raise EmbedError(f"Cannot reach the Iconify API for {icon}: {error}") from error


def _svg_ratio(svg: str) -> float:
    """Return width divided by height of an SVG, from its viewBox or size attributes."""
    root = re.search(r"<svg[^>]*>", svg, re.S)
    tag = root.group(0) if root else ""
    box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', tag)
    if box:
        width, height = float(box.group(1)), float(box.group(2))
    else:
        w, h = re.search(r' width="([\d.]+)', tag), re.search(r' height="([\d.]+)', tag)
        if not (w and h):
            raise EmbedError("Cannot determine the size of an SVG icon.")
        width, height = float(w.group(1)), float(h.group(1))
    if not width or not height:
        raise EmbedError("An SVG icon has a zero size.")
    return width / height


def _png_ratio(data: bytes) -> float:
    """Return width divided by height of a PNG, read from its header."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) < 24:
        raise EmbedError("A local .png icon is not a valid PNG file.")
    width, height = struct.unpack(">II", data[16:24])
    if not width or not height:
        raise EmbedError("A local .png icon has a zero size.")
    return width / height


def _load_local(file_id: str, icons_dir: Path | None) -> tuple[bytes, str, float]:
    """Read a local icon.

    Args:
        file_id: Id starting with ``local__``.
        icons_dir: Folder searched recursively by file name without extension.

    Returns:
        The file content, its MIME type and its aspect ratio.

    Raises:
        EmbedError: If the setting is missing, the name is invalid, or no file matches.
    """
    name = file_id[len(LOCAL_PREFIX):]
    if not _LOCAL_NAME.fullmatch(name):
        raise EmbedError(f"Invalid local icon name: {file_id}")
    if icons_dir is None or not icons_dir.is_dir():
        raise EmbedError(f"{ICONS_PATH_VARIABLE} is not set or is not a folder; cannot use {file_id}.")
    matches = sorted(p for p in icons_dir.rglob("*") if p.is_file() and p.stem == name and p.suffix in _LOCAL_SUFFIXES)
    if not matches:
        raise EmbedError(f"Local icon not found: {name} (looked for .svg and .png in {icons_dir}).")
    file = matches[0]
    if file.stat().st_size > MAX_ICON_BYTES:
        raise EmbedError(f"Local icon is larger than {MAX_ICON_BYTES} bytes: {file.name}")
    data = file.read_bytes()
    mime = _LOCAL_SUFFIXES[file.suffix]
    ratio = _svg_ratio(data.decode("utf-8", "replace")) if mime == "image/svg+xml" else _png_ratio(data)
    return data, mime, ratio


def _load_iconify(file_id: str, color: str, fetch: Fetcher) -> tuple[bytes, str, float]:
    """Download an Iconify icon and measure it.

    Args:
        file_id: Id in the form ``prefix__name``.
        color: Colour for monochrome icons.
        fetch: Function that downloads ``prefix:name`` as SVG bytes.

    Returns:
        The SVG bytes, its MIME type and its aspect ratio.

    Raises:
        EmbedError: If the id is malformed or the icon does not exist.
    """
    prefix, separator, name = file_id.partition("__")
    if not (separator and _ICONIFY_PART.fullmatch(prefix) and _ICONIFY_PART.fullmatch(name)):
        raise EmbedError(f"Invalid icon id {file_id!r}: use prefix__name, for example logos__python.")
    icon = f"{prefix}:{name}"
    data = fetch(icon, color)
    if not data.lstrip().startswith(b"<svg"):
        raise EmbedError(f"Icon not found: {icon}. Search again instead of guessing names.")
    return data, "image/svg+xml", _svg_ratio(data.decode("utf-8", "replace"))


def embed_icons(
    path: Path, color: str = DEFAULT_COLOR, icons_dir: Path | None = None, fetch: Fetcher = fetch_iconify
) -> dict[str, float]:
    """Fill the trailing ``files`` block of a diagram with the icons its images use.

    The rest of the file is left byte for byte unchanged. The result is validated as JSON
    before it is written, so a failure never damages the diagram.

    Args:
        path: Diagram source file whose ``files`` key is the last top-level key.
        color: Colour for monochrome Iconify icons.
        icons_dir: Folder with local icons, if configured.
        fetch: Downloads ``prefix:name`` as SVG bytes; replaceable for tests.

    Returns:
        The aspect ratio (width divided by height) of each newly embedded icon.

    Raises:
        EmbedError: If the diagram cannot be read, an icon cannot be resolved, or ``files`` is
            not the last top-level key.
    """
    text = path.read_text(encoding="utf-8")
    try:
        diagram = json.loads(text)
    except ValueError as error:
        raise EmbedError(f"Cannot read diagram {path}: {error}") from error
    existing = diagram.get("files") or {}
    file_ids = dict.fromkeys(
        element["fileId"]
        for element in diagram.get("elements", [])
        if element.get("type") == "image" and not element.get("isDeleted") and isinstance(element.get("fileId"), str)
    )

    files: dict[str, dict] = {}
    ratios: dict[str, float] = {}
    for file_id in file_ids:
        if file_id in existing:
            files[file_id] = existing[file_id]
            continue
        if file_id.startswith(LOCAL_PREFIX):
            data, mime, ratio = _load_local(file_id, icons_dir)
        else:
            data, mime, ratio = _load_iconify(file_id, color, fetch)
        encoded = base64.b64encode(data).decode("ascii")
        files[file_id] = {"id": file_id, "mimeType": mime, "dataURL": f"data:{mime};base64,{encoded}", "created": CREATED_STAMP}
        ratios[file_id] = ratio

    start = text.rfind('"files"')
    tail = re.fullmatch(r'"files"\s*:\s*\{.*\}(\s*\}\s*)', text[start:], re.S) if start >= 0 else None
    if not tail:
        raise EmbedError('The "files" key must be the last top-level key of the diagram (use "files": {}).')
    updated = text[:start] + '"files": ' + json.dumps(files, indent=2) + tail.group(1)
    if json.loads(updated).get("files") != files:
        raise EmbedError("Rewriting the files block failed validation; the diagram was not changed.")
    path.write_text(updated, encoding="utf-8")
    return ratios


def main(argv: list[str] | None = None) -> int:
    """Run the command line interface.

    Args:
        argv: Arguments without the program name; defaults to ``sys.argv``.

    Returns:
        Process exit code: 0 on success, 1 on failure.
    """
    parser = argparse.ArgumentParser(description="Embed icons into the files block of a .excalidraw diagram.")
    parser.add_argument("diagram", type=Path, help="Diagram source file (.excalidraw)")
    parser.add_argument("--color", default=DEFAULT_COLOR, help=f"Colour for monochrome icons (default {DEFAULT_COLOR})")
    parser.add_argument("--env-file", type=Path, default=Path(".env"), help="Optional .env with %s" % ICONS_PATH_VARIABLE)
    args = parser.parse_args(argv)
    try:
        ratios = embed_icons(args.diagram, args.color, resolve_icons_dir(args.env_file))
    except (EmbedError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for file_id, ratio in ratios.items():
        print(f"{file_id}: width/height = {ratio:.3f}")
    print(f"Embedded {len(ratios)} new icon(s). Set each image width to height * ratio.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
