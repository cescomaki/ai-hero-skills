# Icons

Optional. An icon is an `image` element that shows a technology, an actor or a well-known artifact faster than its label does. It supplements the label and never replaces it.

Icons come from the public [Iconify](https://iconify.design) API or from a local folder. The renderer itself is offline for icons: `scripts/embed_icons.py` downloads or reads each icon once and stores it in the `files` block of the diagram.

## When to use an icon

- Use one for named systems and technologies (for example Python, SQLite, React) and for actors such as a user.
- Do not decorate every label. Do not use an icon for a concept that has no recognisable symbol; use a shape.
- Do not use icons when the user asked for a minimal or hand-drawn look.

## Icon ids

| Source | Id in Iconify | `fileId` in the diagram |
|---|---|---|
| Iconify | `logos:python` | `logos__python` |
| Local file `bank.svg` or `bank.png` | not applicable | `local__bank` |

The colon becomes two underscores because a colon in a `fileId` renders a blank canvas.

## Choose a set

Use one monochrome set and at most one logo set per diagram. A local folder counts as one set.

| Need | Set | Licence |
|---|---|---|
| Brand and technology logos (multicolour) | `logos`, `devicon` | CC0, MIT |
| Generic glyphs (monochrome, takes `--color`) | `lucide`, `tabler`, `mdi` | ISC, MIT, Apache-2.0 |

Check the licence before publishing a diagram outside the repository. Brand logos are trademarks of their owners.

## Workflow

1. Search. Only use ids that a search returned. Do not guess names.

```bash
curl -s "https://api.iconify.design/search?query=database&prefixes=logos,lucide&limit=10"
```

   The response lists ids such as `lucide:database` under `icons`. Try synonyms if nothing fits.

2. Add one `image` element for each occurrence, with `fileId` as described above, `"files": {}` unchanged, and `width` equal to `height` for the first pass. Sizes:

| Role | Height |
|---|---|
| Hero system | 64 to 96 px |
| Primary node | 40 to 56 px |
| Inline | 24 to 32 px |

   Place the icon inside, or directly above or beside, its shape with at least 12 px padding. Give shapes of the same rank the same icon size.

3. Embed. The `files` key must be the last top-level key of the file.

```bash
.venv/bin/python skills/productivity/excalidraw/scripts/embed_icons.py <name>.excalidraw
```

   - `--color <hex>` sets the colour of monochrome Iconify icons (default `#1e3a5f`). Use one colour per diagram.
   - The script prints each new icon's `width/height` ratio. Set every image `width` to `height * ratio`.
   - It is safe to run again. Entries already in `files` are kept, and the rest of the file is not changed.
   - It writes nothing if any icon fails.

4. Render and check that every icon is visible, crisp, consistent in size, and clear of labels and arrows. A blank canvas means a bad `fileId`.

## Local icons

Use local icons for logos that Iconify does not have.

- Set `EXCALIDRAW_ICONS_PATH` to the icon folder, in the environment or in the optional `.env` file (the environment wins). Example: `EXCALIDRAW_ICONS_PATH=/home/me/icon-library`. Keep the folder outside the repository, or commit only icons whose licence allows it.
- Supported formats are `.svg` and `.png`. SVG is preferred. A PNG should be at least twice its display size. A file larger than 1 MB is rejected.
- The folder is searched recursively by file name without extension. Keep names unique, and use only letters, digits, `-` and `_` (no `__`).
- List the icons before choosing one:

```bash
find "$EXCALIDRAW_ICONS_PATH" -type f \( -name '*.svg' -o -name '*.png' \)
```

- Local icons are embedded unchanged and are not recoloured. Choose files that fit the palette.

## Add icons to an existing diagram

1. Read the diagram and note the `x`, `y`, `width`, `height` and `id` of the target shapes.
2. Add `image` elements with new unique ids. Do not change existing elements except to move neighbours that would overlap.
3. Move `files` to the end of the file if needed (add `"files": {}` if it is missing), then run `embed_icons.py`.
4. Render and compare with the previous PNG to confirm that nothing else moved.

## Fallback

If the Iconify API is unreachable, or no icon fits, continue without icons and tell the user which icons were skipped. Never block a diagram on an icon.
