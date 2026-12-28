## What it does

`documentation-writer` helps create or update software documentation for a specific reader and goal. It uses Diataxis to shape tutorials, how-to guides, reference, and explanations, and checks factual claims against the code, tests, configuration, or other source that owns them.

It does not replace the repository's focused workflows for specs, decisions, research notes, pull requests, or documents written for agents.

## When to reach for it

Type `/documentation-writer`, or the agent reaches for it automatically when a request involves creating or substantially changing software documentation.

Reach for it for a README, API reference, tutorial, how-to guide, architecture explanation, runbook, or onboarding guide. For a spec, ADR or glossary, research note, PR body, or agent-facing document, use the specialist skill instead.

## The reader's goal

Diataxis keeps four kinds of documentation distinct:

| Reader is trying to | Write |
|---|---|
| Learn by following a guided task | A tutorial |
| Solve a specific problem | A how-to guide |
| Look up a system fact | Reference |
| Understand why or how something works | An explanation |

For a new document or substantial rewrite, the skill confirms the reader, goal, scope, and structure before drafting. A small, explicit edit can proceed directly.

## Common questions

**Does this replace the other writing-related skills?**

No. `/to-spec`, `/domain-modeling`, `/research`, `/pr`, and `/writing-for-agents` keep their specific artifacts and processes. `documentation-writer` fills the general software documentation role.

**Will an implementer subagent follow the same documentation rules?**

Yes. The implementation flow tells subagents handling documentation work to start with a fresh context and call `documentation-writer`. A ticket that already approves the audience and structure can serve as that approval.

## It's working if

- The document's type and intended reader are clear.
- Its examples work or are checked against the repository.
- Claims reflect current behavior rather than guesses.
- The new document fits the repository's existing structure and does not duplicate another source of truth.

## Where it fits

`documentation-writer` is a reach-for-it-anytime writing skill. It complements [research](https://aihero.dev/skills-research), which gathers facts, and [domain-modeling](https://aihero.dev/skills-domain-modeling), which owns glossary and ADR work. For the full skill map, see [ask-matt](https://aihero.dev/skills-ask-matt).
