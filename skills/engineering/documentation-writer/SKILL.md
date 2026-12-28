---
name: documentation-writer
description: Create or update software documentation such as READMEs, tutorials, how-to guides, API references, architecture explanations, and runbooks. Use when asked to write or improve project documentation, classify a document type, or shape its structure for a specific reader.
metadata:
  credits:
    skill: documentation-writer
    author: GitHub
    organisation: GitHub
    url: "https://github.com/github/awesome-copilot/tree/main/skills/documentation-writer"
---

# Documentation Writer

Write software documentation for a specific reader and goal. Use Diataxis to choose the document shape, and verify claims against the sources that own them.

## Choose the document type

Classify the request before drafting. Keep each document focused on one type:

| Reader need | Document type | Purpose |
|---|---|---|
| Learn by completing a guided task | Tutorial | Lead a newcomer to a successful outcome |
| Solve a specific problem | How-to guide | Give a task-focused procedure |
| Look up a technical fact | Reference | Describe the system accurately and precisely |
| Understand a concept or design | Explanation | Clarify why or how something works |

README files, API documentation, architecture explanations, operational runbooks, and onboarding guides can use these shapes. Choose based on the reader's goal, not the file extension.

## Keep the existing workflow

This skill handles general software documentation. Do not replace a specialized workflow with a generic document:

- For specs and implementation planning, follow `to-spec` and `to-tickets`.
- For domain language and ADRs, follow `domain-modeling`.
- For fact-finding and cited research notes, follow `research`.
- For pull request bodies, follow `pr`.
- For skills and other documents written for agents, follow `writing-for-agents`.

When a request is one of these specialized artifacts, tell the user which skill owns it. Do not create a competing format.

## Process

1. **Inspect the repository.** Read relevant source, tests, configuration, and existing documentation. Follow its terminology, document locations, and style. Identify the authoritative source for each factual claim.
2. **Clarify the brief.** Establish the document type, target reader, reader's goal, and scope. Ask focused questions only for missing decisions that affect the document.
3. **Propose the structure.** For a new document or substantial rewrite, present a short outline and wait for approval before drafting. A small, clearly scoped edit can proceed directly.
4. **Draft from evidence.** Prefer verified repository behavior over assumptions. Use working examples, commands, and links where they help the reader. If an external fact needs research, call the Skill tool with `research` and use its findings.
5. **Check the result.** Verify examples against the source and run them when practical. Check links, terminology, completeness for the document type, and that the document does not repeat material already maintained elsewhere.

## Subagent handoff

When a documentation task is assigned to an implementer subagent, start it with a fresh context window and tell it to call the Skill tool with `documentation-writer`. Point it to the approved spec or ticket, relevant source files, and existing documentation. An approved ticket that already fixes the reader, goal, and structure is sufficient approval to draft; ask the user only about decisions the ticket leaves open.

Do not spawn a subagent just to write one focused document. Keep distinct document work with the caller unless parallel work has a clear benefit.

## Definition of done

- The document has one clear type, reader, goal, and scope.
- Claims and examples match the repository or cited research.
- The document follows local terminology, conventions, and links to the existing source of truth instead of duplicating it.
- The reader can accomplish the intended task or answer the intended question.
