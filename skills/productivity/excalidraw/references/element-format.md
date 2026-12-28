# Element format

The source is a standard `.excalidraw` JSON file. You can also open and edit it at excalidraw.com. Never paste real data there.

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "ai-hero-skills",
  "elements": [],
  "appState": { "viewBackgroundColor": "#ffffff" },
  "files": {}
}
```

## Required fields

| Element | Required | Common optional |
|---|---|---|
| all | `id` (unique), `type`, `x`, `y` | `strokeColor`, `strokeStyle` (`solid`, `dashed`) |
| `rectangle`, `ellipse`, `diamond` | `width`, `height` | `backgroundColor`, `fillStyle` (`solid`), `boundElements` |
| `text` | `text`, `fontSize`, `fontFamily` | `containerId`, `textAlign`, `verticalAlign` |
| `arrow`, `line` | `width`, `height`, `points` | `startBinding`, `endBinding` |

Excalidraw fills the other fields. It does not fill `fontSize` or `fontFamily`, so the renderer rejects text without them.

Font families: `3` monospace (default, see the palette), `5` hand-drawn (sketches only), `6` plain.

`points` are relative to the element's `x` and `y`. The first point is `[0, 0]`.

## Labelled shapes and connected arrows

A label is a separate text element. Link it in both directions: `containerId` on the text and `boundElements` on the shape. The renderer wraps the text and places it inside the shape. Still give the text an `x` and `y` near the shape's centre, so that the file opens correctly in the editor.

An arrow does not move to its shapes during rendering. Set its `x`, `y` and `points` so that it stops about 8 px from each shape. Bindings keep it attached when someone edits the file.

```json
[
  { "id": "api", "type": "rectangle", "x": 0, "y": 0, "width": 200, "height": 80,
    "backgroundColor": "#a5d8ff", "fillStyle": "solid",
    "boundElements": [{ "id": "api-label", "type": "text" }, { "id": "call", "type": "arrow" }] },
  { "id": "api-label", "type": "text", "x": 60, "y": 28, "text": "API", "fontSize": 20,
    "fontFamily": 5, "containerId": "api", "textAlign": "center", "verticalAlign": "middle" },
  { "id": "db", "type": "ellipse", "x": 360, "y": 0, "width": 200, "height": 80,
    "boundElements": [{ "id": "call", "type": "arrow" }] },
  { "id": "call", "type": "arrow", "x": 208, "y": 40, "width": 144, "height": 0,
    "points": [[0, 0], [144, 0]],
    "startBinding": { "elementId": "api", "focus": 0, "gap": 8 },
    "endBinding": { "elementId": "db", "focus": 0, "gap": 8 } }
]
```

To label an arrow, add a text element whose `containerId` is the arrow's `id`, and list it in the arrow's `boundElements`.

## Colours and style

Take every colour and style default from [color-palette.md](color-palette.md).

## Styled templates

Excalidraw fills most fields, so a few properties are enough. Use these as a base.

```json
{ "id": "zone", "type": "rectangle", "x": 0, "y": 0, "width": 640, "height": 400,
  "strokeColor": "#1e3a5f", "backgroundColor": "#eff6ff", "fillStyle": "solid",
  "strokeWidth": 2, "strokeStyle": "dashed", "roughness": 0, "opacity": 100,
  "roundness": { "type": 3 } }
```

```json
{ "id": "title", "type": "text", "x": 0, "y": -90, "text": "Title", "fontSize": 36,
  "fontFamily": 3, "strokeColor": "#1e40af", "roughness": 0 }
```

A marker dot is an `ellipse` of 12 × 12 with the same fill and stroke (`#3b82f6`).

## Icons

An icon is an `image` element. See [icons.md](icons.md) for choosing and embedding icons. `fileId` is `prefix__name` (two underscores) for Iconify, or `local__name` for a local file. Leave `files` empty and run `embed_icons.py`; never write base64 by hand. `width` is `height * ratio`, where the script prints the ratio.

```json
{ "id": "icon-python", "type": "image", "x": 100, "y": 100, "width": 48, "height": 48,
  "fileId": "logos__python", "status": "saved", "scale": [1, 1] }
```

An image cannot hold text. Keep its label as a separate text element and bind arrows to the surrounding shape.
