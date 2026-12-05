# Agent Readiness and Knowledge Elicitation Toolkit

A platform-neutral toolkit for turning human expertise into clear, delegatable, verifiable instructions for AI agents.

It is designed for people using Claude Code, Codex, Cursor, OpenClaw, local agents, cloud agents, automation systems, or custom multi-agent workflows.

Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

## The problem

Installing an agent is easy. Making it useful is harder.

Most valuable work depends on tacit knowledge:

- what you check automatically
- which exceptions matter
- what “good enough” means
- which sources you trust
- when you escalate
- which risks make you stop
- how you recognize that something feels wrong

This toolkit helps extract that knowledge and convert it into reusable operating specifications.

## What is included

- `GUIDE.md` — complete operating model
- `AGENT_READINESS_INTERVIEW.md` — structured interview
- `WORKFLOW_EXTRACTION_PROMPT.md` — paste-ready workflow elicitation prompt
- `skills/agent-readiness-interviewer/SKILL.md` — reusable interview skill
- decision, delegation, role, handoff, completion, and automation templates
- three worked examples
- machine-readable delegation schema, with a valid and an invalid example in `schemas/examples/`
- readiness checklist
- Discord announcement
- MIT license

## Recommended sequence

1. Run the readiness interview.
2. Extract one workflow at a time.
3. Convert each workflow into a delegation specification.
4. Define decisions, exceptions, escalation, and completion criteria.
5. Assign the work to a narrowly scoped agent.
6. Verify execution independently.
7. Capture corrections as durable improvements.

## Core principle

Do not begin with “What can this agent do?”

Begin with:

> What recurring outcome do I need, how do I currently produce it, and what evidence proves it was done correctly?

## Safety posture

Every workflow should define scope, permissions, prohibited actions, escalation triggers, validation, recovery, and human approval points.

## Worked example

The Foundation repository's [worked example](https://github.com/pathfinder-systems/ai-power-user-foundation/tree/v1.1/worked-example) follows one rule through all four toolkits. This toolkit covers its first two steps: the interview (`1-interview.md`), where the expert's own description of the work turns out to be a shortcut and becomes five checkable rules, and the delegation spec (`1-delegation-spec.json`). The next handoff is Toolkit 02's source authority registry. The example is in the repository only, not in the ZIP files or the complete editions; the link opens it as released with version 1.1.

## Use at your own risk

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [LICENSE.md](LICENSE.md).
