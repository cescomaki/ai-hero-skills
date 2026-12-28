---
name: excalidraw
description: Create clear Excalidraw diagrams and PNG images for learning, explanations, workflows, comparisons, and code concepts. Use when making visual learning material or when a topic will be easier to understand as a diagram, including diagrams with icons.
---

# Excalidraw

Create a visual explanation rather than a decorative picture. A good diagram answers one question and makes its flow or relationship understandable with the labels removed.

## Purpose

Use this skill for teaching diagrams, process flows, system explanations, before-and-after comparisons, and concept maps.

For learning workspaces, save the source and image inside the workspace:

- `./diagrams/<name>.excalidraw`
- `./diagrams/<name>.png`

Outside a workspace, follow the repository convention for diagrams. If no convention exists, save sources in `./diagrams/` and PNGs beside them.

## Workflow

1. State the diagram's purpose and audience. Reduce it to one main idea.
2. Read [design-guide.md](./references/design-guide.md) and [color-palette.md](./references/color-palette.md).
3. Read [element-format.md](./references/element-format.md) before writing JSON.
4. Build a short visual story with no more than about 15 main shapes.
5. Use real names for technical diagrams and synthetic values for examples.
6. Use icons only when they identify a named technology or actor. Read [icons.md](./references/icons.md).
7. Render the source to PNG and inspect the result. Fix overlaps, clipped text, bad arrows, unreadable labels, or inconsistent icons.

## Icons

The icon workflow is optional.

To embed Iconify or local icons:

```bash
python skills/productivity/excalidraw/scripts/embed_icons.py <name>.excalidraw
```

The script reads only `EXCALIDRAW_ICONS_PATH` from `.env`. It may fetch public icons from `api.iconify.design`. It keeps every embedded icon in the `.excalidraw` file. A missing icon must not block the diagram.

To render:

```bash
python skills/productivity/excalidraw/scripts/render_excalidraw.py <name>.excalidraw
```

The renderer needs Playwright and Chromium. It also loads pinned Excalidraw packages from `esm.sh`. All icon data must be embedded before rendering.

Setup, where diagram rendering is available:

```bash
python -m pip install playwright
python -m playwright install chromium
```

## Learning Integration

When `/teach` creates a visual explanation:

- link the PNG from the lesson with a relative HTML image link
- keep the `.excalidraw` source beside the PNG
- add the diagram to `reference/` or `lessons/` only if it has a learning purpose
- record the concept in `learning-records/` when the diagram reveals a durable lesson

Use a diagram when it can teach structure, flow, or comparison more clearly than prose. Do not turn every paragraph into a diagram.

## Definition of done

- The source is valid `.excalidraw` JSON.
- The PNG is rendered from the current source.
- The visual was inspected and corrected.
- Colours come from the palette.
- Icons are embedded and justified, or no icons are used.
- No secrets or real personal data appear.
