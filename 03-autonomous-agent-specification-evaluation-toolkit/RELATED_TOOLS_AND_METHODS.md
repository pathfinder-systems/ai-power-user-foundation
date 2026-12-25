# Related Tools and Methods

This Foundation is a method, not a tool. It can sit underneath any of the tools below: run the tool's workflow, and use the Foundation for source authority, contracts, evidence packets, and independent evaluation.

Descriptions were checked in December 2026. These projects change quickly, so check their current documentation.

## 1. Spec-driven development tools

| Tool | Core idea | Workflow | Foundation counterpart |
|---|---|---|---|
| GitHub Spec Kit (MIT) | gives coding agents a structured process with reusable templates | a project constitution, then for each feature: specify, plan, tasks, implement; recent versions add a converge step | constitution: `AGENTS.md` and operating conventions; specify: execution specification; tasks: task decomposition; implement: task orders and completion packets |
| Kiro specs (AWS) | a feature becomes three files: requirements, design, and tasks; a bug fix replaces requirements with a bug file of current, expected, and unchanged behavior | a feature starts from requirements or from design, then tasks; tasks can run in dependency-ordered waves | requirements: acceptance criteria; design: constraint architecture and ADRs; tasks: decomposition; unchanged behavior: the completion packet's "behavior intentionally unchanged" |
| OpenSpec (MIT) | agree on what to build before code is written, with a light spec layer; each change is its own folder | propose, apply, archive; a change holds a proposal, spec changes, a design, and tasks; archiving merges the change into the living specs | change folder: task order and spec delta; archive: document classes and archive rules |
| BMAD Method (MIT) | an agile process with specialist agents, where planning depth scales with the size of the work | small changes go straight to build; larger work is clarified, planned and designed, sliced, then built and verified | specialist roles: orchestration guide; slicing: decomposition |

What these tools add: commands, automation, and a fixed flow inside your editor or agent.

What the Foundation adds that these usually leave to you:

- knowledge elicitation before the spec (Toolkit 01);
- source authority and workspace hygiene (Toolkit 02);
- evidence packets and independent evaluation (this toolkit);
- rules for live systems, promotion, and security (Toolkit 04).

If your team already writes specs in one of these tools, keep that spec as the authority. Don't rewrite it into the Foundation's templates. Compare it with the execution specification and add only what is missing, usually approvals, stop conditions, the independent reviewer, and the evidence each acceptance criterion needs. Record in the source-authority registry that the tool's spec wins for scope and design.

## 2. Design principles

**12-Factor Agents** (HumanLayer) lists principles for building reliable LLM applications. Several match this Foundation, fully or in part:

| Factor | Foundation counterpart |
|---|---|
| Own your context window | Toolkit 02: durable and situational context, routing |
| Contact humans with tool calls | approval and escalation rules; blocker packets |
| Small, focused agents | bounded tasks and single-purpose roles |
| Launch, pause, and resume with simple APIs | progress continuity and session handoffs |
| Unify execution state and business state | partly: progress logs and task ledgers record enough to resume. The factor goes further and derives the current step and pending approvals from the same event history, so there is no second state to drift. `LONG_RUNNING_AGENT_HARNESS.md` section 6 shows that approach for steps with side effects or approvals. |
| Compact errors into the context window | failure and recovery; packets that report what failed |

## 3. Open standards

| Standard | What it is | Where the Foundation covers it |
|---|---|---|
| AGENTS.md | an open Markdown format for agent instructions, stewarded by the Agentic AI Foundation under the Linux Foundation | Toolkit 02 `INSTRUCTION_FILES.md`; Toolkit 04 `templates/AGENTS_MD_TEMPLATE.md` |
| Agent Skills | a folder with a `SKILL.md` file (name and description in frontmatter, instructions in the body) plus optional scripts, references, and assets, loaded only when needed | the four `skills/` folders, one in each toolkit, follow it |
| Model Context Protocol (MCP) | a protocol for connecting agents to tools and data | Toolkit 04 `AGENT_THREAT_MODEL.md`, section 4 |

## 4. Further reading

- Anthropic, "Effective harnesses for long-running agents" (November 2025): https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic, "Demystifying evals for AI agents" (January 2026): https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Anthropic, "Migrating our Messages API to Rust" (November 2026): https://www.anthropic.com/research/migrating-api-to-rust
- Simon Willison, "The lethal trifecta for AI agents" (June 2025): https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- OWASP Top 10 for Agentic Applications (December 2025): https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- OWASP MCP Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html
- AGENTS.md: https://agents.md
- Agent Skills specification: https://agentskills.io/specification
- 12-Factor Agents: https://github.com/humanlayer/12-factor-agents
- GitHub Spec Kit: https://github.com/github/spec-kit
- Kiro specs: https://kiro.dev/docs/specs/
- OpenSpec: https://github.com/Fission-AI/OpenSpec
- BMAD Method: https://github.com/bmad-code-org/BMAD-METHOD
