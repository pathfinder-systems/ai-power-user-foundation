# AI-Assisted Systems Engineering Handbook — Complete Edition

> Platform-neutral handbook, harness, templates, checklists, examples, and schema for trustworthy AI-assisted development.


---

# Readme

A platform-neutral operating standard for building, changing, validating, and promoting real software systems with AI assistance.

> **Explore freely, implement against verified contracts, and promote only with evidence.**

## Included

- full engineering handbook
- reusable engineering harness
- quick-start workflow
- task, completion, blocker, promotion, ADR, and repository-guidance templates
- architecture, contract, security, AI-change, and promotion checklists
- focused bug-fix, API-contract, data-pipeline, and background-job examples
- machine-readable task-contract schema

## Scope

This resource starts after a workflow has been clarified and specified. It focuses on implementation, integration, validation, operation, and promotion.

---

# Handbook

## 1. The harness is the system

AI can inspect, draft, patch, test, and automate. Trust comes from the surrounding harness:

- explicit outcome and scope
- verified source authority
- known unknowns
- architecture and contract boundaries
- least-privilege tools
- validation and evidence
- approval, rollback, and continuity

The agent is a component. The harness governs the work.

## 2. Engineering lifecycle

### Explore

Use isolated prototypes, mock data, and reversible experiments. Label assumptions and never present exploratory success as production readiness.

### Build

Implement the selected approach against verified contracts. Keep the change bounded and stop on material uncertainty.

### Validate

Run risk-proportional tests, contract checks, integration checks, and agent-behavior evals. Distinguish passed, failed, and untested.

### Review

Compare implementation with intent, protected behavior, permissions, and operational consequences.

### Promote

Move work into a trusted environment only after applicable gates pass and approvals are recorded.

### Operate

Make failures detectable, retries bounded, state recoverable, and ownership explicit.

### Improve

Turn repeated failures into tests, guardrails, documentation, or evals.

## 3. Engineering hierarchy

Interpret tasks in this order:

1. **Product:** problem, user, outcome, acceptance, non-goals.
2. **Architecture:** ownership, boundaries, data flow, dependencies, failure domains.
3. **Contracts:** schemas, fields, types, routes, paths, keys, errors, compatibility.
4. **Implementation:** smallest correct change, explicit inputs/outputs, maintainability.
5. **Agent behavior:** role, tools, permissions, memory, retries, stop conditions.
6. **Security:** authentication, authorization, secrets, untrusted input, side effects.
7. **Operations:** runtime, logs, metrics, alerts, rollback, recovery, ownership.
8. **Human experience:** clear state, uncertainty, errors, approvals, consequences.

## 4. Task contracts

Every meaningful task should define:

- objective
- lane: Explore, Build, or Promote
- allowed scope
- out of scope / do not change
- source-of-truth artifacts
- unknowns requiring inspection
- risk
- validation
- acceptance criteria
- required return packet

Do not guess through a material unknown. Inspect the artifact, request it, or label the work as a prototype.

## 5. Source-of-truth discipline

For an existing system, authority usually ranks as:

1. current executable code and configuration
2. schemas and tests
3. current generated artifacts
4. verified system state
5. real payloads and logs
6. official dependency documentation
7. maintained project documentation
8. clearly labeled inference

Before changing a contract, inspect its definition, consumers, tests, artifacts, compatibility requirements, and migration behavior.

Never invent, rename, coerce, remove, or silently add fields, routes, paths, environment keys, types, permissions, or fallback behavior without authority.

## 6. Modular architecture

Most growing systems need clearer boundaries, not microservices.

Prefer a modular monolith until a demonstrated need exists, such as:

- strong security isolation
- separate operational ownership
- independent scaling
- incompatible runtime requirements
- distinct availability targets

Organize by meaningful capability where practical. The test is simple:

> Can a new contributor quickly find the owner of this behavior?

## 7. Thin entrypoints

HTTP routes, jobs, CLI commands, webhooks, message consumers, UI handlers, and agent tools should generally:

1. parse input
2. validate the boundary
3. call an application use case
4. translate the result

They should not own business formulas, raw SQL, provider logic, hidden retries, filesystem policy, or duplicated decision rules.

Routes and jobs should call shared application logic rather than call one another.

## 8. Domain, application, and infrastructure

Separate:

- **domain rules:** what is valid and how business behavior works
- **application orchestration:** coordinates one use case
- **infrastructure adapters:** database, filesystem, provider, queue, model API

Domain rules should be testable without a web framework, database, or provider SDK.

Use a visible composition root to assemble settings, adapters, use cases, routes, jobs, logging, and observability. Avoid hidden global services and import-time side effects.

## 9. Configuration discipline

Separate configuration categories:

| Type | Example | Owner |
|---|---|---|
| Deploy | database URL, credentials | typed environment settings |
| Business policy | formulas, thresholds | versioned code or policy contract |
| Temporary override | rollout flag | audited store with expiry |
| User preference | display, notifications | settings store |

Load environment values in one bounded place. Do not scatter secret access or hide business policy in deployment configuration.

## 10. Data authority and storage

For every important data type, define:

- authoritative source
- derived views
- mutable or immutable status
- writer ownership
- reader expectations
- retention and rebuildability
- stale-data detection
- recovery path

Distinguish source data, runtime state, derived artifacts, reports, cache, scratch data, and audit history. A generated report must not silently become source truth.

## 11. Concurrency and ownership

Define:

- which process owns each writable resource
- connection lifetime
- transaction boundaries
- serialization or overlap policy
- migration ownership
- cleanup and recovery ownership
- shared provider-session rules

A locally correct code change may still violate runtime ownership.

## 12. Partial failure and idempotency

Multi-system workflows rarely share one atomic transaction. Design for partial failure using:

- idempotency keys
- durable operation records
- explicit status transitions
- bounded retries
- outbox or reconciliation patterns
- compensation and repair workflows
- audit receipts

A retry must not duplicate the original action.

## 13. No silent failure

Avoid bare exceptions, catch-all defaults, missing values converted to zero, invalid records silently dropped, or success states that hide partial completion.

Distinguish missing, stale, unavailable, invalid, unauthorized, and partially complete states.

A good error exposes where it failed, what was attempted, whether a partial write occurred, and what the operator should do next.

## 14. Observability

A trustworthy system should answer:

- what happened
- when
- which input and actor
- which code path and version
- which external systems
- what failed and whether it retried
- current state

Use consistent identifiers such as `request_id`, `operation_id`, `job_id`, `run_id`, `artifact_id`, and `policy_version`.

## 15. Security and agent tools

Prefer:

```text
AI request
→ validated structured command
→ bounded application capability
→ logged result
```

Avoid arbitrary shell, database, secret, or production control when a narrow tool will do.

Permission tiers:

- read-only inspection
- reversible write
- risky write with approval and rollback
- blocked-by-default destructive or production actions

Read access does not imply write access. Write access does not imply permission to delete, publish, spend, message, trade, or deploy.

## 16. Tests and agent evals

Tests verify software behavior for known cases.

Evals verify agent behavior across tasks, such as whether it:

- inspects before editing
- asks for missing schemas
- preserves protected files
- keeps scope bounded
- runs or reports validation
- stops on source conflict
- returns a useful completion packet

Use both.

## 17. Validation ladder

| Change | Appropriate validation |
|---|---|
| Docs | readability, links, unintended-file check |
| Pure function | unit test, type/lint |
| API | request/response and invalid-payload tests |
| Storage | write/read, failure, atomicity |
| UI | smoke test, screenshot, state preservation |
| Job | dry run, timeout, retry, overlap, logs |
| Security boundary | negative tests, access and leakage checks |
| High stakes | staged rollout, audit evidence, human approval |

A passing test matters only when it proves the behavior that matters.

## 18. Promotion gates

Apply the gates relevant to the change:

- **Contract:** schemas and compatibility
- **Functional:** acceptance and edge cases
- **Regression:** affected and protected behavior
- **Data:** no silent loss, duplication, coercion, or lineage break
- **Agent:** bounded tools, retries, stops, observable decisions
- **Security:** least privilege, secrets, untrusted input, destructive controls
- **Operations:** detection, logs, recovery, ownership
- **Human approval:** high-impact external or irreversible action

## 19. Stop conditions

Stop and return a blocker packet when:

- a required contract cannot be verified
- authoritative sources conflict
- compatibility would silently break
- permissions are unavailable
- validation cannot distinguish real success
- irreversible action lacks approval
- scope expands materially
- rollback is required but undefined
- current behavior is too unclear to modify safely

Stopping safely is a valid outcome.

## 20. Change discipline

Preserve current behavior unless the task explicitly changes it.

Avoid:

- unrelated refactoring
- speculative abstraction
- duplicate sources of truth
- hidden fallback behavior
- broad rewrites for focused problems
- mixing architectural cleanup into feature work

Improve architecture at natural change points: a new route family, provider, consumer, storage contract, repeated defect, high-risk action, or reliability failure.

## 21. Task size and anti-micro-staging

Use one bounded task for one coherent decision, implementation, or inspection result.

Split when a contract is unknown, approval is required, a safety boundary changes, or independent evidence is needed.

Before adding a stage, ask:

1. What new decision will it enable?
2. What new evidence will it create?
3. Why can it not be combined safely?
4. What risk justifies the handoff?

## 22. Completion packets

Every meaningful implementation should report:

- status and objective
- lane
- files or components changed
- behavior changed
- behavior intentionally unchanged
- contracts inspected
- validation run and not run
- artifacts
- assumptions and risks
- promotion state
- rollback
- next action

This lets the next human or agent continue without chat archaeology.

## 23. Durable repository guidance

Keep concise project rules in `AGENTS.md`, `CONTRIBUTING.md`, or an equivalent owner document.

Include layout, build and test commands, architecture rules, contract safety, security constraints, high-risk areas, documentation expectations, definition of done, and return format.

Every durable rule should prevent a realistic failure.

## 24. Minimal viable harness

Start with:

1. task contract
2. source-of-truth rule
3. do-not-change list
4. validation command
5. completion packet

Then add permission tiers, promotion gates, observability, architecture checks, evals, approvals, and a task/result ledger.

## 25. Final principles

1. Inspection beats guessing.
2. Contracts beat plausible assumptions.
3. Small bounded changes beat broad rewrites.
4. Validation beats confidence.
5. Least privilege beats convenience.
6. Explicit failure beats silent fallback.
7. Idempotency beats hopeful retry.
8. Evidence beats self-reported completion.
9. Natural change points beat architecture theater.
10. Promotion requires more evidence than exploration.
11. Durable artifacts beat chat history.
12. The harness is part of the product.

---

# Engineering Harness

## Operating principle

Work in three trust lanes:

1. **Explore** — isolated, reversible, assumption-labeled.
2. **Build** — implemented against verified contracts.
3. **Promote** — trusted use only after evidence and approval.

## Required task contract

Define:

- objective
- lane
- allowed scope
- do not change
- source-of-truth artifacts
- material unknowns
- risks
- validation
- acceptance criteria
- required return packet

## Implementation loop

1. inspect current state
2. identify governing contracts
3. state intended change
4. choose the smallest viable implementation
5. implement within scope
6. validate locally
7. inspect integration and likely regressions
8. record evidence
9. stop rather than silently expand scope

## Default constraints

### Must

- inspect before editing
- preserve verified contracts
- validate affected behavior
- report exact changes
- disclose checks not run
- preserve continuity

### Must not

- invent fields, routes, schemas, paths, keys, permissions, or fallbacks
- expose secrets
- hide failures
- broaden scope silently
- deploy or perform irreversible actions without approval
- claim completion without evidence

### Prefer

- minimal reversible changes
- existing dependencies
- explicit errors
- modular ownership
- deterministic checks
- structured tools over raw shell

### Escalate

- source conflict
- missing authority
- destructive migration
- production change
- security-sensitive action
- ambiguous recipient
- unavailable rollback

## Completion

Return a completion packet, blocker packet, or prototype-only packet. Never return unsupported “done.”

---

# Quick Start

```text
Read and follow the engineering harness.

Lane: Explore | Build | Promote

Objective:

Allowed scope:

Do not change:

Source-of-truth artifacts:

Unknowns to inspect:

Risks:

Validation commands:

Acceptance criteria:

Return:
Use the completion or blocker packet.
```

```text
Inspect before editing.
Do not invent fields, routes, schemas, env keys, paths, types, permissions, or fallbacks.
Keep the change bounded.
Preserve existing contracts unless explicitly authorized.
Run the relevant validation.
Report changes, protected non-changes, evidence, risk, rollback, and next action.
Stop on material uncertainty.
```

---

# Task Contract

| Field | Value |
|---|---|
| Task ID | |
| Lane | Explore / Build / Promote |
| Owner | |
| Risk | Low / Medium / High / Critical |

## Objective

## Allowed scope

## Out of scope / do not change

## Source-of-truth artifacts

| Subject | Location | Authority |
|---|---|---|
| | | |

## Known facts

## Unknowns requiring inspection

## Risks

## Validation

## Acceptance criteria

## Required return

Completion packet / blocker packet / prototype-only packet

---

# Completion Packet

## Status

Complete / Partially Complete / Blocked / Prototype Only

## Task ID and lane

## Objective

## Result

## Files or components changed

## Behavior changed

## Behavior intentionally unchanged

## Contracts inspected

## Validation performed

## Validation not performed and why

## Generated artifacts

## Assumptions

## Risks and limitations

## Promotion state

Exploration only / Build complete / Ready for review / Approved / Promoted

## Rollback

## Human review required

## Next action

---

# Blocker Packet

## Status

Blocked

## Task ID

## Objective

## Blocker

## Why proceeding would be unsafe or unsupported

## Evidence

## Missing artifact, permission, decision, or contract

## Work completed safely before stopping

## Files or systems changed

## Recommended resolution

## Next action

---

# Promotion Review

## Change and destination

## Contract gate
- [ ] schemas validate
- [ ] compatibility is preserved or intentionally versioned

## Functional gate
- [ ] acceptance criteria pass
- [ ] relevant edge cases pass

## Regression gate
- [ ] affected tests pass
- [ ] protected behavior remains intact

## Data gate
- [ ] no silent loss, duplication, or coercion
- [ ] lineage and migration behavior are explicit

## Agent gate
- [ ] tools, retries, and stops are bounded
- [ ] decisions are observable

## Security gate
- [ ] secrets protected
- [ ] least privilege preserved
- [ ] destructive behavior controlled

## Operations gate
- [ ] failures detectable
- [ ] logs useful
- [ ] recovery and ownership defined

## Human approval
- [ ] approved
- [ ] rejected
- [ ] conditions required

## Decision and evidence

---

# Architecture Decision Record

## ADR ID and title

## Status

Proposed / Accepted / Rejected / Superseded

## Context

## Decision

## Alternatives considered

## Why this option

## Contracts affected

## Operational consequences

## Security consequences

## Compatibility or migration impact

## Rollback or reversal

## Evidence

## Review date

---

# Agents Md Template

## Evidence first

Before changing a route, function, field, schema, database column, environment key, artifact path, or cross-file contract:

1. inspect the current source of truth
2. identify consumers and tests
3. do not invent, rename, coerce, or drop fields without authority
4. preserve compatibility unless explicitly approved

## Scoped changes

Keep each task focused. Do not mix unrelated cleanup or refactors into requested work.

## Architecture

- keep entrypoints thin
- keep business rules testable
- bound external systems behind adapters
- make jobs and routes call shared application logic
- avoid hidden global state and import-time side effects

## Failure handling

- no bare exceptions
- no silent defaults
- preserve missing, stale, invalid, and unavailable states
- include useful error context

## Security

- do not expose secrets
- use least privilege
- prefer structured tools over arbitrary shell
- require approval for production, destructive, or external side effects

## Validation and completion

Report what ran, what passed, what failed, what did not run, files changed, behavior changed, protected non-changes, risks, rollback, and next action.

---

# Pre Implementation

- [ ] objective and lane are clear
- [ ] allowed and prohibited scope are explicit
- [ ] source authority is named
- [ ] material unknowns are listed
- [ ] consumers and dependencies are identified
- [ ] risk and permissions are classified
- [ ] validation and acceptance are observable
- [ ] rollback and approvals are considered

---

# Architecture Review

- [ ] owning capability is clear
- [ ] entrypoints remain thin
- [ ] business rules are testable
- [ ] external systems are bounded
- [ ] dependency direction is clear
- [ ] new abstraction solves a demonstrated problem
- [ ] shared-resource ownership is explicit
- [ ] failure and observability boundaries are adequate
- [ ] unrelated cleanup is excluded

---

# Contract Change

- [ ] canonical contract and real fixtures inspected
- [ ] consumers identified
- [ ] names, types, requiredness, nullability verified
- [ ] missing and unknown states preserved
- [ ] compatibility and migration documented
- [ ] boundary validation and contract tests exist
- [ ] generated artifacts remain consistent
- [ ] rollback or compatibility fallback is defined

---

# Ai Generated Change Review

- [ ] source truth inspected
- [ ] no field, path, key, type, permission, or fallback invented
- [ ] scope stayed bounded
- [ ] protected behavior remains unchanged
- [ ] no silent exception or fallback added
- [ ] retries are bounded and idempotent
- [ ] resource ownership is respected
- [ ] tests match risk and are reported accurately
- [ ] completion packet and rollback are adequate

---

# Security Review

- [ ] authentication and authorization are explicit
- [ ] object-level access is controlled
- [ ] secrets and sensitive data are protected
- [ ] untrusted input and tool output are validated
- [ ] prompt-injection risk is considered
- [ ] agent access follows least privilege
- [ ] destructive actions require approval
- [ ] production access and audit trail are controlled

---

# Promotion Gates

- [ ] contract gate
- [ ] functional gate
- [ ] regression gate
- [ ] data gate
- [ ] agent-permission gate
- [ ] security gate
- [ ] operations and recovery gate
- [ ] explicit human approval where required

---

# Focused Bug Fix

## Objective
Fix incorrect date filtering without changing response fields.

## Do not change
Database schema, authentication, unrelated report logic, deployment configuration.

## Inspect
Current route, filter helper, contract tests, real failing examples, timezone and inclusivity behavior.

## Validate
Reproduce, add regression test, run contract tests, verify response shape unchanged.

---

# Api Contract Change

## Objective
Add an optional filter while preserving existing behavior when absent.

## Inspect
Request schema, route, downstream consumers, clients, fixtures, contract tests.

## Must
Validate the new field, document type and nullability, preserve response fields, add compatibility tests.

## Must not
Rename fields, infer undocumented defaults, or change unrelated routes.

---

# Data Pipeline Change

## Objective
Add a derived metric without changing source fields or historical artifacts.

## Must
Preserve source data, missingness, lineage, and downstream compatibility.

## Must not
Convert missing values to zero, silently drop invalid rows, or rewrite history.

## Validate
Schema, fixtures, invalid input, lineage, and consumer compatibility.

---

# Background Job Change

## Objective
Add reconciliation for incomplete external operations.

## Required design
Durable state, idempotency, bounded retry, timeout, overlap policy, logs, manual rerun, terminal states.

## Must not
Call a route for reuse, retry forever, duplicate actions, hide partial completion, or start on import.

## Validate
Dry run, duplicate execution, retry limit, timeout, partial failure, rerun, and log receipt.

---

# Discord Post

I put together a free **AI-Assisted Systems Engineering Handbook** for anyone using AI coding assistants or agents to build real software, data pipelines, APIs, background jobs, automation, or production-relevant systems.

This resource focuses on what happens after prompting and specification: how to implement, integrate, validate, operate, and safely promote changes without letting AI-assisted speed create hidden architectural or operational debt.

It covers:

- Explore → Build → Validate → Review → Promote → Operate
- source-of-truth and contract discipline
- bounded tasks and do-not-change rules
- modular architecture and thin entrypoints
- data authority, schema safety, and compatibility
- concurrency, idempotency, retries, and partial failure
- least-privilege agent tooling and approval gates
- tests, agent evals, promotion gates, rollback, and recovery
- completion packets, blocker packets, and durable handoffs

The core rule is:

**Explore freely, implement against verified contracts, and promote only with evidence.**
