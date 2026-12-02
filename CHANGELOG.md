# Changelog

## 1.1 (unreleased)

Practices from a long-running project with several AI agents and a non-coding owner, rewritten for general use, plus additions from current published practice and research.

### 01 — Agent Readiness and Knowledge Elicitation Toolkit

- The `agent-readiness-interviewer` skill follows the Agent Skills format: `argument-hint` moved into `metadata`, a `license` field added, and the description says when to use it.

### 02 — Reliable AI Workspace Toolkit

- Added `SESSION_MEMORY_PROTOCOL.md`: identity, preferences, top-three memory, handoff card, append-only ledger, task history, docs index, heartbeats, and a context budget.
- The session memory protocol gains upkeep rules: append day to day, consolidate only through an approved proposal, keep provenance, and never turn untrusted content into memory.
- Added `DOC_CLASSES_AND_ARCHIVE_RULES.md`: document classes, one owner document per subject, the docs index, same-session updates, and archive rules.
- Added `INSTRUCTION_FILES.md`: one canonical `AGENTS.md` with pointers from tool-specific files, nested files, what belongs, size, and lint checks.
- Added `tools/instruction_lint.py`, which checks instruction files for broken links and imports, missing paths, secrets, machine-specific paths, copied lines, missing pointers, placeholders, and time-bound wording.
- Added `templates/WORKSTREAM_STATUS_MAP_TEMPLATE.md`: one authoritative page of what each workstream may do right now.
- Guide section 6 gains "Exact search before ranked search". Sections 11 and 13 and the checklist cover instruction files and memory upkeep.
- The `workspace-integrity-audit` skill follows the Agent Skills format.

### 03 — Autonomous Agent Specification and Evaluation Toolkit

- Added `ORCHESTRATION_GUIDE.md`: owner, orchestrator, implementer, and architect roles, the order and review loop, order rules, the forward block, and working with an owner who doesn't code.
- Added `templates/TASK_ORDER_TEMPLATE.md`: a self-contained task order with a session context block.
- Added `LONG_RUNNING_AGENT_HARNESS.md`: initializer and working sessions, a JSON feature list with pass flags, a progress file, a start script, and a routine for each session.
- Added `AGENT_BEHAVIOR_TESTS.md`: tasks, graders, trials, pass@k and pass^k, capability and regression suites, and isolation.
- Added `RELATED_TOOLS_AND_METHODS.md`: how the Foundation relates to Spec Kit, Kiro, OpenSpec, BMAD, 12-Factor Agents, AGENTS.md, Agent Skills, and MCP, with further reading.
- Guide sections 8 and 9 point to the new guides. Section 13 describes people moving outward as evidence grows.
- The `specification-engineer` skill follows the Agent Skills format.

### 04 — AI-Assisted Systems Engineering Handbook

- Added `OPERATING_CONVENTIONS.md`: defaults with reasons for scoping, audits, review, live systems, configuration files, and records.
- Added `CODE_GRAPH_WORKFLOW.md`: look up a name's connections before changing a cross-file contract.
- Added `SCHEDULED_AGENT_OPERATOR_PATTERN.md`: fixed action registry, encoded dependencies, freshness rules, and the scheduling gate for unattended agents.
- Added `HOOKS_AS_ENFORCEMENT.md`: the enforcement ladder, hook points, design rules, a tested example hook, stop checks, and rollout.
- Added `AGENT_THREAT_MODEL.md`: the lethal trifecta, where untrusted content enters, the OWASP Top 10 for Agentic Applications mapped to controls, MCP server guidance, supply chain, and a worksheet.
- Added `VERIFICATION_FIRST_ENGINEERING.md`, generalized from Anthropic's write-up of its Messages API migration:
  - the old system as reference, through shadow traffic and checkpoint comparison;
  - mismatch records that hold shape, not content, and are grouped by fingerprint;
  - the inner, seam, outer, and memory loops;
  - why a verifier is not the ship decision;
  - people moving outward;
  - review comments turned into approved rules;
  - a worked nightly shadow-comparison example.
- Added `templates/SHADOW_COMPARISON_PLAN.md` and `checklists/TEST_INTEGRITY.md`. The AI-generated change review and promotion gates checklists gain matching items.
- Handbook section 17 adds a validation row for migrations, and section 25 adds a thirteenth principle: when generation is cheap, build verification first.
- Added `templates/REVIEW_PACKET.md` and `checklists/GIT_SESSION.md`.
- Added `tools/template_check.py`, which checks a filled packet or task order for missing, empty, and placeholder sections and for possible secrets.
- The completion packet gains independent evaluation, documentation updated, and checkpoint logging decision. The blocker packet gains current state and rollback, and decision needed. Handbook section 22 explains when to use each packet.
- `templates/AGENTS_MD_TEMPLATE.md` becomes a full `AGENTS.md` starting point: overview, commands, routing, guardrails, and protected areas.
- The security review checklist gains items for the lethal trifecta, untrusted tool output, third-party components, instruction-file changes, memory, and audit logs.
- Handbook sections 15, 16, and 23 point to the new guides.

### Foundation index

- The bootstrap prompt also inspects hooks, permission settings, and installed skills, plugins, and tool servers. It can propose a canonical instruction file, hooks, a threat model, and a long-running harness.

### Complete editions

- Each toolkit's single-file complete edition includes the 1.1 additions above.

## 1.0 (2026-07-24)

- First release: four toolkits, the foundation index, and the bootstrap prompt.
