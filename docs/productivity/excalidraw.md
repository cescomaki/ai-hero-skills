## What it does

`excalidraw` creates visual explanations as `.excalidraw` source files and rendered PNG images. It applies a small, consistent visual vocabulary, embeds optional icons, and keeps technical diagrams tied to real names and synthetic examples.

It is not a generic drawing tool. It makes diagrams only when a diagram has a clear teaching purpose, and it separates editable source from rendered output.

## When to reach for it

Type `/excalidraw`, or the agent reaches for it automatically when a task would be clearer as a flow, comparison, system view, timeline, or concept map.

Reach for it when teaching or explaining a topic with visual structure. Use [teach](https://aihero.dev/skills-teach) for a full multi-session course, [prototype](https://aihero.dev/skills-prototype) for a runnable example, and [research](https://aihero.dev/skills-research) to gather the source material first.

## Prerequisites

The skill works without a workspace. In a learning workspace, it saves diagrams under `./diagrams/`.

Rendering needs Python with Playwright and Chromium. Icon embedding can use Iconify or a local SVG or PNG folder configured by `EXCALIDRAW_ICONS_PATH`.

## Diagram workflow

The skill chooses the smallest structure that teaches the point:

| Need | Structure |
|---|---|
| One source feeds many targets | Fan-out |
| Many sources feed one target | Convergence |
| Steps over time | Timeline or assembly line |
| System with trust boundaries | Dashed zones |
| Before and after | Side-by-side comparison |
| Repeating improvement loop | Cycle |

It checks the rendered PNG, not only the JSON. The visual should have a clear reading order, at least 80 px of room near connected shapes, readable labels, and no clipped text. Icons identify systems or actors and do not decorate every box.

## Common questions

**Will it use icons on every diagram?**

No. Icons are optional. The skill uses an icon only when it identifies a named technology or actor and when the icon set is consistent.

**Where do the files go?**

In a teaching workspace, the source goes to `./diagrams/<name>.excalidraw` and the PNG goes to `./diagrams/<name>.png`. Outside one, the skill follows the repository's diagram convention or uses `./diagrams/`.

**Can the PNG be regenerated?**

Yes. The `.excalidraw` file is the source, and the PNG is generated from it.

## It's working if

- The diagram answers one question from a glance.
- The source and PNG have matching names.
- Technical names match the source material.
- Examples use synthetic data.
- The PNG has no overlap or clipped text.
- Icons are embedded in the source and visible in the PNG.

## Where it fits

`excalidraw` is a reach-for-it-anytime visual skill. It can support [teach](https://aihero.dev/skills-teach), [research](https://aihero.dev/skills-research), architecture explanations, and documentation work without owning the learning process.

When you are unsure which skill or flow fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you over the whole set.
