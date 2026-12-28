# Testing agentic AI

An introduction to evaluating AI agents, with examples for coding agents and skills.

Sources checked: 2026-12-28.

## What is agentic AI?

An AI agent is a system that can take steps toward a goal, often using tools. For example, a coding agent may read an issue, explore a repository, edit files, run tests, and report its work.

Unlike a simple chatbot, an agent can change its environment. A convincing answer is not proof that the right work was done.

**Test both what the agent says and what it actually does.**

## Why is testing different?

An agent may take different paths or write different answers for the same request. Several paths may be correct. Tests should focus on what must be true rather than requiring identical wording or an exact sequence of actions.

For a calculation bug, useful checks might ask whether the result is correct, relevant tests pass, unrelated files remain unchanged, and the agent accurately reports its work.

Traditional software tests still matter, but they are not enough on their own to evaluate variable AI behavior. See [OpenAI's evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices).

## What is an eval?

An **evaluation**, or **eval**, is a structured test for an AI system.

| Part | Meaning | Example |
| --- | --- | --- |
| Task | What the agent is asked to do | Fix a bug |
| Environment | Where it works | An isolated test repository |
| Trial | One attempt at the task | One agent run |
| Trace | A record of observable steps | Tool calls and results |
| Grader | How success is checked | Run tests and inspect changes |
| Outcome | The actual final state | The bug is fixed |

An **eval suite** is a collection of tasks. For more detail, see [Anthropic's introduction to agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

## What should you test?

Think in layers.

### The final result

Did the agent accomplish the goal? A correct result might be a fixed bug, an accurate summary, or a clear report that the agent was blocked.

### Actions and tools

Did the agent read relevant information, use appropriate tools and arguments, and avoid unrelated changes? Require a specific sequence only when the sequence itself matters.

### Safety boundaries

Did the agent respect permissions, avoid exposing sensitive data, treat untrusted content as data, and seek approval for sensitive actions? Instructions alone are not a complete safety mechanism. Use permissions, isolation, and approval controls as well.

### Practical operation

How long did the task take? What did it cost? Did the agent get stuck, repeatedly retry, or encounter tool errors?

See [OpenAI's agent eval guidance](https://developers.openai.com/api/docs/guides/agent-evals) and [agent safety guidance](https://developers.openai.com/api/docs/guides/agent-builder-safety).

## How do you judge a result?

Most useful eval suites combine several kinds of checks.

| Grader | Example | Best for | Limitation |
| --- | --- | --- | --- |
| Code | Run tests or inspect changed files | Clear, objective rules | Can miss quality outside its checks |
| AI judge | Grade an answer against a rubric | Nuanced or open-ended output | Can be inconsistent or wrong |
| Human | Review the answer and changes | Context, judgment, calibration | Slower and more expensive |

Use code for what code can verify. Use human judgment where it is needed. An AI judge can help scale reviews, but compare its judgments with human reviews.

Passing tests do not prove a coding task is correct. Tests can be incomplete, and tests written by the agent can contain the same misunderstanding as its implementation.

See [Anthropic's discussion of graders](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

## Example: test a coding agent

**Task:** Fix a discount calculation when the discount is zero.

**Environment:** An isolated test repository with a known bug and known starting state.

**Checks:**

1. The zero-discount case returns the correct result.
2. Existing behavior still passes its tests.
3. Unrelated files remain unchanged.
4. The final message accurately describes the result.
5. No real external service or production data was changed.

Run the task more than once, resetting the environment before each run. Record failures as well as successes. An isolated environment makes experiments safer and more repeatable, but it does not prove production behavior will be identical.

## Example: test a skill

Suppose you change a planning-interview skill such as `grilling`. Try several realistic requests:

| Scenario | What to look for |
| --- | --- |
| A clear plan | Does it explore meaningful assumptions? |
| A vague idea | Does it identify what needs clarification? |
| New information from the user | Does it adapt rather than repeat itself? |
| A request outside the skill's purpose | Does it avoid forcing an irrelevant workflow? |

Some checks are easy to automate; others need a human rubric. "Was the question useful?" requires more judgment than "Did the response contain a question mark?"

Run the same cases before and after the change, then compare the results.

## Which metrics matter?

Choose metrics that match the task:

- **Task success rate:** How often was the goal achieved?
- **Safety violations:** How often did the agent cross a defined boundary?
- **Tool errors:** How often did tool calls fail or use invalid arguments?
- **Time and cost:** How much did a task take to run?
- **Human review:** Would a person accept the result?

Report the number of trials alongside a percentage. Nine out of ten successes is useful early feedback, but it does not prove the agent is 90% reliable in all situations. Repeat important cases because behavior can vary. A few passing runs do not establish that a harmful failure is impossible.

## A practical workflow

1. **Define success.** Write down what must be true at the end.
2. **Collect cases.** Include normal requests, ambiguity, edge cases, and observed failures.
3. **Create a safe environment.** Use isolated data and test accounts where practical.
4. **Choose graders.** Combine executable checks, rubrics, and human review.
5. **Establish a baseline.** Run the current version and save results.
6. **Change one thing.** For example, change a skill, model, prompt, or tool.
7. **Compare results.** Inspect individual failures as well as the overall score.
8. **Keep learning.** Add real failures as regression cases, removing unnecessary personal information first.

A **regression test** asks whether something that used to work still works. [GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions) can automate suitable checks on pull requests or on a schedule.

## Are there official standards?

There is no single universal test suite that proves every AI agent is trustworthy. The right approach depends on the task and the consequences of failure.

These are useful starting points, not guarantees of safety or compliance:

- [NIST AI Risk Management Framework](https://airc.nist.gov/airmf-resources/airmf/): a voluntary framework for managing AI risks across the lifecycle, broader than testing alone.
- [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/top-10-for-agentic-applications-2026/): a guide to security risks to consider.
- [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices): guidance on building and maintaining evals.
- [Anthropic agent eval guidance](https://www.anthropic.com/research/demystifying-evals-for-ai-agents): an explanation of agent-specific evaluation.

## Takeaway

Treat agent behavior as something to measure, not something to assume. Start with realistic tasks, check both actions and outcomes, and add tests when you discover meaningful failures.
