# Colour palette and style

This file is the single source for colours and style. Change it to restyle every diagram. Do not invent colours: if nothing fits, use Component or Neutral.

## Shape colours

Every semantic purpose has a light fill and a darker stroke. Always pair them.

| Purpose | Fill | Stroke |
|---|---|---|
| Component (built, in scope) | `#93c5fd` | `#1e3a5f` |
| Secondary component | `#bfdbfe` | `#1e3a5f` |
| Data store | `#a7f3d0` | `#047857` |
| External system, user, trigger | `#fed7aa` | `#c2410c` |
| AI or agent | `#ddd6fe` | `#6d28d9` |
| Proposed, changed or decision | `#fef3c7` | `#b45309` |
| Differs from the design, warning | `#fee2e2` | `#dc2626` |
| Not built (use `strokeStyle: dashed`) | `#f1f5f9` | `#64748b` |

## Zone colours

A zone is a large dashed container that groups shapes, for example a layer or a trust boundary.

| Zone | Fill | Stroke |
|---|---|---|
| Neutral zone | `#eff6ff` | `#1e3a5f` |
| Agent or AI zone | `#f5f3ff` | `#6d28d9` |
| Highlighted zone | `#fffbeb` | `#b45309` |

## Text colours

| Level | Colour | Use |
|---|---|---|
| Title | `#1e40af` | Diagram title and zone headings |
| Subtitle | `#3b82f6` | Subheadings |
| Detail | `#64748b` | Notes and annotations |
| On light fill | `#374151` | Text inside shapes |
| Differs | `#dc2626` | Text that marks a difference |

## Evidence blocks

A code snippet or data example is a rectangle with fill `#1e293b`. Use `#22c55e` for synthetic JSON or data text and `#e2e8f0` for code.

## Lines

| Element | Colour |
|---|---|
| Arrow | Stroke colour of the source shape |
| Divider, tree line, timeline | `#1e3a5f` or `#64748b` |
| Marker dot | Fill and stroke `#3b82f6` |

## Style defaults

| Property | Value |
|---|---|
| `roughness` | `0` (crisp). Use `1` only for a deliberate sketch. |
| `fontFamily` | `3` (monospace). Use `5` (hand-drawn) only for a deliberate sketch. |
| `strokeWidth` | `2` for shapes and arrows, `1` for dividers, `3` for the main flow only. |
| `opacity` | `100`. Use colour and size for hierarchy, not transparency. |
| Rectangles | `"roundness": { "type": 3 }`. Zones also use `strokeStyle: dashed`. |
| Canvas | `#ffffff` |

## Icons

| Property | Value |
|---|---|
| Monochrome icon colour (`--color`) | `#1e3a5f`, or `#ffffff` on a dark fill |
| Preferred monochrome set | `lucide` |
| Preferred logo set | `logos` |
| Logos | Keep their own colours. |
