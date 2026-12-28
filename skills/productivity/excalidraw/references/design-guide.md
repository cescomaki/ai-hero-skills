# Design guide

How to make a diagram that explains something instead of only listing boxes.

## Principles

- A diagram argues one point. State the point first, then choose the layout.
- Isomorphism test: with the text removed, the structure alone should still suggest the concept.
- Education test: a reader must learn something concrete, such as a real name from the code or a synthetic example value.
- Default to no container. Put free-floating text on the canvas and add a shape only when it carries meaning. Aim for fewer than 30 % of texts inside shapes.

## Layout

| Rank | Size |
|---|---|
| Hero | about 300 × 150 |
| Primary | about 180 × 90 |
| Secondary | about 120 × 60 |
| Small | about 60 × 40 |

- The most important element gets the most empty space around it.
- Flow runs left to right or top to bottom. Use a radial layout only for hub and spoke.
- Every relationship needs an arrow. Position alone does not show a relationship.
- Leave at least 80 px between connected shapes so that arrow labels fit.

## Patterns

| Concept | Pattern |
|---|---|
| One source feeds many targets | Fan-out: one shape with arrows to a column of shapes |
| Many sources feed one target | Convergence |
| Layers or hierarchy | Stacked zones, or a tree made of lines and text |
| Two situations compared | Side-by-side zones with the same inner structure |
| Transformation | Assembly line: shapes in a row with the data shown between them |
| Boundary or trust zone | Dashed rounded zone around the shapes it contains |
| Cycle | Arrows that return to the first step |

## Shapes

| Concept | Shape |
|---|---|
| Label, description, annotation | Free-floating text |
| Start, trigger, user | `ellipse` |
| Process, component, step | `rectangle` |
| Decision | `diamond` |
| Marker on a timeline or bullet | Small `ellipse` of 10 to 20 px |

## Typography

- Title: font size 32 to 36, colour Title. Add a subtitle of size 18 in the Detail colour under it.
- Zone heading: font size 24, with a short number or label.
- Shape label: font size 18 to 20. Detail text: 16.
- Do not use a font size below 16.

## Hierarchy through detail

- Use a banner at the bottom of a zone for a rule or constraint that applies to the whole zone, for example the authentication rule.
- Use small numbered markers or a legend instead of long sentences in shapes.
- Use a dark evidence block for a code or data example only when it teaches something.

## Checklist before rendering

- One purpose, at most about 15 main shapes.
- Every colour comes from the palette. Colour groups related items.
- Every arrow starts and ends at the intended shape and has a label if its meaning is not obvious.
- Icons identify things and never decorate every box.
- Names match the code. Data is synthetic.
