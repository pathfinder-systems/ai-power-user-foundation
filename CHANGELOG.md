# Changelog

## 1.1 (in progress)

Practices from a long-running project with several AI agents and a non-coding owner, rewritten for general use.

### 02 — Reliable AI Workspace Toolkit

- Added `SESSION_MEMORY_PROTOCOL.md`: identity, preferences, top-three memory, handoff card, append-only ledger, task history, docs index, heartbeats, and a context budget.
- Added `DOC_CLASSES_AND_ARCHIVE_RULES.md`: document classes, one owner document per subject, the docs index, same-session updates, and archive rules.
- Added `templates/WORKSTREAM_STATUS_MAP_TEMPLATE.md`: one authoritative page of what each workstream may do right now.
- Guide section 6 gains "Exact search before ranked search".

### 03 — Autonomous Agent Specification and Evaluation Toolkit

- Added `ORCHESTRATION_GUIDE.md`: owner, orchestrator, implementer, and architect roles, the order and review loop, order rules, the forward block, and working with an owner who doesn't code.
- Added `templates/TASK_ORDER_TEMPLATE.md`: a self-contained task order with a session context block.

### 04 — AI-Assisted Systems Engineering Handbook

- Added `OPERATING_CONVENTIONS.md`: defaults with reasons for scoping, audits, review, live systems, configuration files, and records.
- Added `CODE_GRAPH_WORKFLOW.md`: look up a name's connections before changing a cross-file contract.
- Added `SCHEDULED_AGENT_OPERATOR_PATTERN.md`: fixed action registry, encoded dependencies, freshness rules, and the scheduling gate for unattended agents.
- Added `templates/REVIEW_PACKET.md` and `checklists/GIT_SESSION.md`.
- Added `tools/template_check.py`, which checks a filled packet or task order for missing, empty, and placeholder sections and for possible secrets.
- The completion packet gains independent evaluation, documentation updated, and checkpoint logging decision. The blocker packet gains current state and rollback, and decision needed. Handbook section 22 explains when to use each packet.

### Complete editions

- Each toolkit's single-file complete edition includes the 1.1 additions above.

### Still planned for 1.1

- Additions from research: hooks as enforcement, instruction-file linting, cross-tool standards (AGENTS.md and Agent Skills), long-running agent harnesses, agent behavior tests, a security threat model, memory upkeep, and how this relates to spec-driven development tools.
- Verification-first practices from Anthropic's write-up of its Messages API migration.

## 1.0 (2026-07-24)

- First release: four toolkits, the foundation index, and the bootstrap prompt.
