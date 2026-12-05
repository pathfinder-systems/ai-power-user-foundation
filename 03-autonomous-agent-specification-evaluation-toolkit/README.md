# Autonomous Agent Specification and Evaluation Toolkit

A platform-neutral toolkit for converting a defined workflow into an execution-ready specification that autonomous or semi-autonomous agents can follow, verify, pause, resume, and complete safely.

It is designed for coding agents, research agents, content agents, planner–worker systems, long-running automations, and multi-session projects.

Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

## What it solves

A good prompt may be enough for a short interaction. It is usually not enough for work that runs for hours, spans sessions, involves several agents, must survive interruption, or requires independent verification.

This toolkit turns intent and context into executable work through five interacting layers:

1. **Intent** — desired outcome, priorities, and trade-offs
2. **Context** — relevant facts, tools, sources, and constraints
3. **Specification** — executable description of the work
4. **Execution** — bounded action with preserved state
5. **Evaluation** — evidence that the result is correct

## Included

- complete guide
- orchestration guide for running several agents with one owner
- task order template for self-contained handoffs between agents
- long-running agent harness for work that spans many sessions
- agent behavior tests: tasks, graders, trials, and regression suites
- related tools and methods: spec-driven tools, open standards, and further reading
- specification builder and review prompts
- reusable specification-engineer skill
- execution, constraint, decomposition, acceptance, evaluation, progress, handoff, and planner–worker templates
- research, content, and software examples
- JSON execution-spec schema, with a valid and an invalid example in `schemas/examples/`
- checklist, Discord post, and MIT license

## Safety posture

- identify source authority
- use least privilege
- require approval for irreversible or high-impact actions
- preserve progress and evidence
- never rely only on agent self-report for completion

## Worked example

The Foundation repository's [worked example](https://github.com/pathfinder-systems/ai-power-user-foundation/tree/v1.1/worked-example) follows one rule through all four toolkits. This toolkit covers step 4: the execution spec (`3-execution-spec.json`), a test suite written from the rules rather than from any order (`3-test-cases.md`, with T-3 in the full template), and the trial records in the results format of `AGENT_BEHAVIOR_TESTS.md` (`evidence/trials.json`). The next handoff is Toolkit 04's task contracts. The example is in the repository only, not in the ZIP files or the complete editions; the link opens it as released with version 1.1.

## Use at your own risk

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [LICENSE.md](LICENSE.md).
