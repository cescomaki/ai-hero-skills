"""Render a .excalidraw file to PNG with headless Chromium and a pinned Excalidraw.

Playwright is imported only when rendering, so validation and the pure helpers work
without the optional ``diagrams`` dependency group.
"""

import argparse
import base64
import json
import math
import sys
from pathlib import Path
from urllib.parse import urlsplit

EXCALIDRAW_VERSION = "0.18.1"
REACT_VERSION = "19.2.5"
CDN_HOST = "esm.sh"
_PACKAGE_URL = f"https://{CDN_HOST}/@excalidraw/excalidraw@{EXCALIDRAW_VERSION}"
MODULE_URL = f"{_PACKAGE_URL}?deps=react@{REACT_VERSION},react-dom@{REACT_VERSION}"
ASSET_URL = f"{_PACKAGE_URL}/dist/prod/"

# Reserved top-level domain: the page is served by the route handler, never by DNS.
PAGE_URL = "https://renderer.invalid/"
TEMPLATE_PATH = Path(__file__).with_name("render_template.html")
# Also applies to redirects, which Playwright route handlers do not see.
CONTENT_SECURITY_POLICY = (
    "default-src 'none'; "
    f"script-src 'unsafe-inline' 'wasm-unsafe-eval' https://{CDN_HOST}; "
    f"connect-src https://{CDN_HOST} data: blob:; "
    f"font-src https://{CDN_HOST} data:; "
    "style-src 'unsafe-inline'; img-src data: blob:; worker-src blob:"
)

PADDING = 20
DEFAULT_SCALE = 2.0
MAX_DIMENSION = 8000
TIMEOUT_MS = 90_000


class DiagramError(Exception):
    """Raised when a diagram cannot be validated or rendered."""


def _is_number(value: object) -> bool:
    """Check for a finite JSON number.

    Args:
        value: Decoded JSON value.

    Returns:
        True for a finite int or float that is not a bool.
    """
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _validate_element(element: object, seen_ids: set[str]) -> None:
    """Validate one element and record its id.

    Args:
        element: Decoded JSON value from the ``elements`` list.
        seen_ids: Ids of the previous elements; updated in place.

    Raises:
        DiagramError: If the element is malformed or its id is repeated.
    """
    if not isinstance(element, dict):
        raise DiagramError("Every element must be a JSON object.")
    element_id = element.get("id")
    if not isinstance(element_id, str) or not element_id:
        raise DiagramError("Every element needs a non-empty string 'id'.")
    if element_id in seen_ids:
        raise DiagramError(f"Duplicate element id: {element_id}")
    seen_ids.add(element_id)
    if not isinstance(element.get("type"), str):
        raise DiagramError(f"Element {element_id} needs a string 'type'.")
    for key in ("x", "y"):
        if not _is_number(element.get(key)):
            raise DiagramError(f"Element {element_id} needs a numeric '{key}'.")
    for key in ("width", "height"):
        if key in element and not _is_number(element[key]):
            raise DiagramError(f"Element {element_id} has a non-numeric '{key}'.")
    points = element.get("points", [])
    if not isinstance(points, list) or not all(
        isinstance(point, list) and len(point) == 2 and all(map(_is_number, point)) for point in points
    ):
        raise DiagramError(f"Element {element_id} has invalid 'points'.")
    if element["type"] == "text":
        # Excalidraw does not default the font fields: omitting them renders a fallback font.
        if not isinstance(element.get("text"), str):
            raise DiagramError(f"Text element {element_id} needs a string 'text'.")
        for key in ("fontSize", "fontFamily"):
            if not _is_number(element.get(key)):
                raise DiagramError(f"Text element {element_id} needs a numeric '{key}'.")


def load_diagram(path: Path) -> dict:
    """Read and validate a .excalidraw file.

    Args:
        path: Diagram source file.

    Returns:
        The decoded diagram.

    Raises:
        DiagramError: If the file cannot be read or is not a renderable diagram.
    """
    # The suffix check comes first so that other files are never opened.
    if path.suffix != ".excalidraw":
        raise DiagramError(f"Input must be a .excalidraw file: {path}")
    try:
        diagram = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DiagramError(f"Cannot read diagram {path}: {error}") from error
    if not isinstance(diagram, dict) or diagram.get("type") != "excalidraw":
        raise DiagramError("Top level must be an object with \"type\": \"excalidraw\".")
    elements = diagram.get("elements")
    if not isinstance(elements, list):
        raise DiagramError("'elements' must be a list.")
    seen_ids: set[str] = set()
    for element in elements:
        _validate_element(element, seen_ids)
    for element in elements:
        if element.get("containerId") and element["containerId"] not in seen_ids:
            raise DiagramError(f"Element {element['id']} has an unknown 'containerId'.")
    if all(element.get("isDeleted") for element in elements):
        raise DiagramError("The diagram has no visible elements.")
    for key in ("appState", "files"):
        if not isinstance(diagram.get(key, {}), dict):
            raise DiagramError(f"'{key}' must be an object.")
    files = diagram.get("files", {})
    for element in elements:
        # The renderer is offline for icons, so their data must be embedded beforehand.
        if element["type"] == "image" and not element.get("isDeleted") and element.get("fileId") not in files:
            raise DiagramError(f"Image {element['id']} has no embedded data: run embed_icons.py first.")
    return diagram


def default_output_path(source: Path) -> Path:
    """Choose where the PNG of a source file goes.

    Args:
        source: Diagram source file.

    Returns:
        ``docs/images/<name>.png`` for sources in ``docs/diagrams/``, else a sibling PNG.
    """
    source = source.resolve()
    folder = source.parent
    if folder.name == "diagrams" and folder.parent.name == "docs":
        folder = folder.parent / "images"
    return folder / f"{source.stem}.png"


def content_bounds(elements: list[dict]) -> tuple[float, float, float, float]:
    """Compute the approximate bounding box of the visible elements.

    Rotation is ignored: the result only guards the size of the PNG.

    Args:
        elements: Validated elements, at least one of them visible.

    Returns:
        ``(min_x, min_y, max_x, max_y)``.
    """
    xs: list[float] = []
    ys: list[float] = []
    for element in elements:
        if element.get("isDeleted"):
            continue
        x, y = element["x"], element["y"]
        # Arrow and line points are relative to the element and may be negative.
        points = element.get("points") or [[0, 0], [element.get("width", 0), element.get("height", 0)]]
        xs.extend(x + point[0] for point in points)
        ys.extend(y + point[1] for point in points)
    return min(xs), min(ys), max(xs), max(ys)


def export_scale(bounds: tuple[float, float, float, float], requested: float) -> float:
    """Reduce the requested scale if the PNG would exceed the maximum side length.

    Args:
        bounds: Bounding box from :func:`content_bounds`.
        requested: Scale asked for by the caller.

    Returns:
        The scale to render with.

    Raises:
        DiagramError: If the requested scale is not a positive finite number.
    """
    if not math.isfinite(requested) or requested <= 0:
        raise DiagramError("Scale must be a positive number.")
    min_x, min_y, max_x, max_y = bounds
    longest = max(max_x - min_x, max_y - min_y) + 2 * PADDING
    return min(requested, MAX_DIMENSION / longest)


def is_allowed_url(url: str) -> bool:
    """Decide whether the browser may request a URL.

    Args:
        url: Absolute request URL.

    Returns:
        True only for HTTPS requests to the pinned CDN host.
    """
    parts = urlsplit(url)
    return parts.scheme == "https" and parts.netloc == CDN_HOST


def _route_request(route) -> None:
    """Serve the template, pass CDN requests through and abort everything else.

    Args:
        route: Playwright route of the intercepted request.
    """
    url = route.request.url
    if url == PAGE_URL:
        route.fulfill(
            body=TEMPLATE_PATH.read_text(encoding="utf-8"),
            content_type="text/html; charset=utf-8",
            headers={"Content-Security-Policy": CONTENT_SECURITY_POLICY},
        )
    elif is_allowed_url(url):
        route.continue_()
    else:
        print(f"Blocked request: {url}", file=sys.stderr)
        route.abort()


def render_png(diagram: dict, scale: float = DEFAULT_SCALE) -> bytes:
    """Render a validated diagram in headless Chromium.

    Args:
        diagram: Diagram returned by :func:`load_diagram`.
        scale: Requested pixel scale.

    Returns:
        PNG file contents.

    Raises:
        DiagramError: If Playwright is missing or rendering fails.
    """
    scale = export_scale(content_bounds(diagram["elements"]), scale)
    try:
        from playwright.sync_api import Error as PlaywrightError
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise DiagramError(
            "Playwright is not installed or failed to load. Run: pip install -e '.[diagrams]' "
            f"&& playwright install chromium (cause: {error})"
        ) from error

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            try:
                context = browser.new_context(service_workers="block")
                context.set_default_timeout(TIMEOUT_MS)
                context.route("**/*", _route_request)
                context.route_web_socket("**/*", lambda socket: socket.close())
                page = context.new_page()
                page.goto(PAGE_URL)
                data_url = page.evaluate(
                    "args => window.renderDiagram(args)",
                    {
                        "moduleUrl": MODULE_URL,
                        "assetUrl": ASSET_URL,
                        "diagram": diagram,
                        "scale": scale,
                        "padding": PADDING,
                    },
                )
            finally:
                browser.close()
    except PlaywrightError as error:
        raise DiagramError(f"Rendering failed: {error}") from error
    return base64.b64decode(data_url.partition(",")[2])


def main(argv: list[str] | None = None) -> int:
    """Run the command line interface.

    Args:
        argv: Arguments without the program name; defaults to ``sys.argv``.

    Returns:
        Process exit code: 0 on success, 1 on a diagram or rendering error.
    """
    parser = argparse.ArgumentParser(description="Render a .excalidraw file to PNG.")
    parser.add_argument("source", type=Path, help="the .excalidraw file")
    parser.add_argument("-o", "--output", type=Path, help="PNG path (default: see SKILL.md)")
    parser.add_argument("--scale", type=float, default=DEFAULT_SCALE, help="pixel scale")
    args = parser.parse_args(argv)
    try:
        output = args.output or default_output_path(args.source)
        if output.suffix != ".png":
            raise DiagramError(f"Output must be a .png file: {output}")
        png = render_png(load_diagram(args.source), args.scale)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(png)
    except (DiagramError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
