# AI-Assisted Systems Engineering Handbook — Complete Edition

> Platform-neutral handbook, harness, templates, checklists, examples, and schema for trustworthy AI-assisted development.


---

# Readme

A platform-neutral operating standard for building, changing, validating, and promoting real software systems with AI assistance.

> **Explore freely, implement against verified contracts, and promote only with evidence.**

## Included

- full engineering handbook
- reusable engineering harness
- operating conventions: defaults with reasons for scoping, review, live systems, and records
- code graph workflow for changing cross-file contracts
- scheduled agent operator pattern for unattended maintenance work
- quick-start workflow
- task, completion, blocker, review, promotion, ADR, and repository-guidance templates
- architecture, contract, security, AI-change, promotion, and git-session checklists
- `tools/template_check.py` for checking filled packets and task orders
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
- independent evaluation
- artifacts
- documentation updated, or why not
- assumptions and risks
- promotion state
- checkpoint logging decision
- rollback
- next action

This lets the next human or agent continue without chat archaeology.

Use the packet that matches the outcome:

- **completion packet** for changes;
- **blocker packet** when work stops safely;
- **review packet** for review-only or investigation work.

For small tasks, keep every heading and write `n/a` where a field does not apply.

Packets are routing receipts, not transcripts. When a packet moves between tools or chats, put the whole packet in one code block so it copies intact.

The **checkpoint logging decision** states whether any durable status map, registry, or memory record needs an update, and why.

Check saved packets with `tools/template_check.py`, which reports missing sections, empty sections, and possible secrets.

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

Return a completion packet, blocker packet, review packet, or prototype-only packet. Never return unsupported “done.”

---

# Operating Conventions

These conventions come from running AI agents on a real, long-lived project with several agents, a non-coding owner, live systems, and months of handoffs. Each one is here because leaving it out caused a real failure.

They are **defaults, each with a reason**, not a checklist.

- When a reason clearly does not apply, use judgment and say so in the completion packet or reply.
- Safety walls (the hard rules in your repository guidance) are different: they stay non-negotiable.
- Situational traps, such as a host quirk or a tool bug, belong in the runbook or owner document for that system, not here.

## 1. Scoping before work

### Map the real scope before writing or accepting a task

Before ordering or starting a change, find:

- every caller of the thing being changed;
- every route, job, or interface that serves the same data;
- downstream validators and consumers, including mirrors in other languages, fixtures, and generated clients;
- the tests that pin the old behavior, and what should happen to each one;
- hash pins, inventories, and registries that list the thing by name.

**Why:** a scope gap found by the implementer costs a full round trip. A scope gap found after merge costs more.

### Classify every search hit

When a search returns hits, mark each one **fix**, **record**, or **not applicable**.

**Why:** an unclassified hit becomes a surprise stop later, usually in the middle of implementation.

### Ask whether a gap is a retired design

A missing dependency, an unused module, or a "broken" link may be something the owner deliberately replaced. Check the history or ask before fixing it.

**Why:** "repairing" a retired design brings back what was removed on purpose.

## 2. Audits and inventories

Audits record findings and continue. Stop once, at the end. Escalate blocking findings together as one batch.

**Why:** halting on the first finding turns one audit into many round trips and hides how big the problem is.

## 3. Review

### A packet is a claim, not proof

Independent review means:

- reading the changed code, not only the summary;
- re-running the tests yourself;
- checking the commit IDs, hashes, and evidence paths named in the packet;
- explaining any difference in test counts before judging.

**Why:** a packet summarizes what its author believes happened. A review that only reads the packet approves the author's blind spots.

### Your own work is never independent review

An agent that wrote or directed an implementation cannot be its independent reviewer. When no independent review happened, say so in the packet.

### Report real test counts from the right environment

Run tests through the project's own environment (its virtual environment, container, or toolchain). Report the actual pass, fail, and skip counts.

**Why:** a test runner that cannot import the project's dependencies may error during collection or skip silently, and the summary can look like a pass when nothing ran.

### Reuse evidence only when nothing relevant changed

Reuse earlier evidence only when the revision, the content, **and** the assumptions are unchanged. Label anything not re-run. Skipped and deselected tests keep their labels. Known failures are never waived for speed.

## 4. Live systems

### Reading versus changing

- Read-only checks are fine when the task needs them.
- Any change to live state (an install, a configuration change, a scheduled job, enabling a service, a merge) needs the owner's explicit approval for that specific action.
- An approval does not carry over to the next action.

### Every change

- **Before:** look at the target, take a backup, and know the undo.
- **After:** verify the result by reading it back.

### One ordered step at a time

Run a step, check its receipt or readback, then run the next step. Never run ordered runbook steps in parallel.

### A failure stops the sequence

After a failure, verify the current state and diagnose before any retry. Never retry blindly.

**Why:** a blind retry after a partial failure can apply half a change twice.

### Respect operating windows

Each runbook should record its operating windows and freshness limits. Work inside them.

## 5. Configuration and secret files

- Never rewrite a configuration or secrets file in full. Change only the keys the task names.
- Make a timestamped backup before every edit.
- Use one edit script that prints the key count before and after the edit, and the backup path.
- If the key count drops unexpectedly, stop and restore from the backup.
- Treat a "file will be created" warning as a wrong target, never as success.
- Never print secret values in logs, packets, memory, or chat.

**Why:** a relative path resolved against the wrong directory can silently create a new, nearly empty file and report success while the real file stays untouched.

## 6. Records

- Durable facts go into the owning document in the same session.
- Reviews, receipts, and logs can live in an evidence folder outside the repository, with a regular backup.
- Anything another agent must rely on has to reach the repository or the task order itself. Local notes, personal memory, and evidence folders are invisible to other agents.
- Every completion packet names the document that was updated, or says why none needed it.

## 7. Mistakes

Own mistakes plainly. Record the lesson where the next session will read it.

**Why:** a lesson kept only in chat is lost at the next context reset.

---

# Code Graph Workflow

Look up how a name is connected before changing anything that other files depend on.

## When to use it

Use it for any task that edits or investigates:

- a function, class, or module;
- a route or API endpoint;
- a JSON or schema field;
- a configuration or environment key;
- an artifact path that one component writes and another reads;
- any other cross-file contract.

**Why:** text search finds where a name appears, not how it is connected. Contracts break through the connections: a caller in another package, a field read by a validator, a test that pins the old shape, or a document that tells the next agent the old behavior.

## What the graph records

| Relation | Meaning |
|---|---|
| defines | a file or module defines a symbol |
| imports | a module imports another |
| calls | a function calls another |
| route_to_function | a route or endpoint is served by a function |
| mentions_field | code reads or writes a named data field |
| uses_config | code reads a configuration or environment key |
| mentions_artifact | code reads or writes a file or artifact path |
| tested_by | a symbol is exercised by a test |
| documented_by | a symbol, route, or field is described in a document |

## Workflow

1. Build or refresh the graph.
2. Look up each target name.
3. Inspect the directly connected source files, tests, and documents before editing.
4. Make the change.
5. If the change renamed or moved symbols, routes, imports, fields, configuration keys, or artifact paths, rebuild the graph and look up the targets again.
6. Put the relevant lookup findings in the completion packet under *Contracts inspected*.

## Rules

- The graph is a generated cache, not a source of truth. Do not commit it unless asked, and rebuild it instead of editing it.
- Documents are routing, not proof. When the graph says a document describes a field, read the code to confirm the current behavior.
- Start small. A first version that parses one language and records the relations above is enough. Use it on real tasks before building a bigger version, and let real friction decide what to add.
- Exact search stays the authority check for a known name (see the Reliable AI Workspace Toolkit guide, *Routing rules*). The graph adds the connections.

## Ways to build one

- **Write a small script.** In Python, the standard `ast` module can record definitions, imports, calls, and string literals that look like fields, keys, or paths. Regular expressions can map routes, tests, and documentation mentions. Write the result as JSON that a second lookup script can query.
- **Use an existing tool.** Open-source code-graph servers can expose a repository's structure to agents over the Model Context Protocol (MCP). Examples include Codebase-Memory, cgraphy, and CodeGraph. Their benchmarks are mostly self-reported, so try one on your own repository before relying on it.

Whichever you choose, keep the six-step workflow. The tool can be replaced; the habit of looking up connections before editing is the point.

---

# Scheduled Agent Operator Pattern

How to let an agent run maintenance work on a schedule without giving it open-ended power.

## The rule

```text
Observe → invoke one fixed action → verify its receipt and the served result → report
```

The operator agent may decide **when** an approved action runs. Your code decides **what** the action does and stays the authority for data, scores, validation, and anything that affects money or accounts.

The operator is not a validator, a decision-maker, an unrestricted command runner, or a second source of truth.

## 1. A fixed action registry

Expose a small, named set of actions and nothing else.

Each action must:

- have a fixed name; unknown names fail closed;
- refuse caller-supplied modules, functions, paths, commands, SQL, or free-form target lists;
- check a capability or role before running;
- take a non-blocking one-run lock, so an overlapping run exits instead of queueing;
- support a dry run;
- enforce hard bounds, for example a maximum item count with a fixed ceiling;
- be idempotent or safely resumable;
- return a structured receipt.

### Receipt fields

| Field | Meaning |
|---|---|
| outcome | completed / failed / skipped |
| healthy | whether the action itself succeeded |
| coverage | processed, failed, and skipped counts |
| scope | what the action was allowed to touch on this run |
| duration | how long it ran |
| failure_category | a precise category whenever the run is not healthy |

Reserve `skipped` for dry runs, work that is already current, and runs with genuinely nothing to do.

### Action registry template

| Action | State | Reads | Writes | Hard dependencies | Bounds | Owner doc |
|---|---|---|---|---|---|---|
| | proposed / commissioned / disabled | | | | | |

## 2. A narrow access boundary

- Put the action surface behind its own default-deny listener, separate from the main service.
- Authenticate every call at both the network layer and the application.
- Expose exact paths only: a health check as a positive control, a discovery endpoint that lists the registry, a run endpoint that invokes one named action, and read-only status endpoints as needed.
- Return no internal paths, URLs, credentials, or raw payloads.

## 3. Dependencies are encoded, not remembered

Write the dependency graph into code. Do not rely on the agent's prompt to remember the order.

An unmet hard dependency is **unhealthy**, not a healthy no-op. Use precise categories:

| Category | Meaning |
|---|---|
| dependency_missing | the upstream artifact is not there |
| dependency_malformed | present, but not the expected artifact or without a readable timestamp |
| dependency_stale | has a real timestamp that is past its age limit |
| dependency_out_of_order | fresh, but older than an upstream artifact it consumed |

## 4. Freshness rules

- Read timestamps from the artifact's own content, never from file modification times. Syncs and copies rewrite modification times on old content.
- Treat a missing, unparseable, or future-dated timestamp as **untrusted**, never as fresh.
- Freshness does not establish order. A downstream artifact older than its upstream is out of order, however fresh it looks.
- Import age limits from the contract that owns them instead of restating them.

## 5. Hard versus degradable inputs

Decide for each input whether a gap blocks the run or is only recorded.

- **Hard:** the downstream result is wrong or unusable without it. Block and report unhealthy.
- **Degradable:** record the gap as coverage in the receipt and keep it alertable, but do not block.
- "Looked and found nothing usable" is a valid final state, not a failure.
- Do not invent a 100% coverage requirement that no contract asks for.

## 6. Keep costly and widening steps out

- Steps that spend money or external quota stay outside the scheduler, under their own controls.
- Pin off any default that could silently widen an action, such as a builder that also syncs from cloud storage whenever credentials happen to be present.

## 7. Healthy is not the same as done

Repair and reconciliation actions report two flags:

- `healthy`: the pass itself did not fail;
- `converged`: no known work remains.

A run can be healthy without being converged. Treat that as bounded progress: it must not announce completion. Alert or continue according to an explicitly reviewed policy.

## 8. The scheduling gate

Do not enable recurring runs until each of these is proven manually:

1. every action is fixed-name, bounded, role-gated, and idempotent or safely resumable;
2. dependency order is encoded in code;
3. freshness-aware no-op behavior is explicit;
4. bound limits, quota limits, partial coverage, and failed writes are alertable states;
5. the final check reads the served output and the underlying artifacts, not only an HTTP status or the action's own success flag;
6. a negative control proves that stale, missing, malformed, unauthorized, and busy states stay distinguishable.

Then roll out in stages:

1. install the schedules **disabled**;
2. run an authenticated, read-only preflight that lists exactly the expected actions;
3. enable one cadence at a time, each with the owner's explicit approval;
4. observe each first natural run before calling it commissioned.

Unhealthy runs exit nonzero and alert. Bound receipt retention by age and file count.

## 9. Explicitly prohibited

Write the prohibited list for your project. Typical entries:

- trading, ordering, payments, or any other action that moves money;
- approvals, promotions, or decisions the owner reserves;
- arbitrary shell, repository changes, filesystem paths, SQL, or configuration editing;
- any path that lets one agent both draft and approve;
- direct access to raw databases;
- credentials in browser code, URLs, logs, or responses.

A report from the operator can inform a decision. It never grants authority.

## 10. Verifying each new action

- Look up the action's connections with the code graph (see `CODE_GRAPH_WORKFLOW.md`).
- Run the focused tests.
- Confirm that each test fails when its safety mechanism is disabled.
- Exercise the real listener only when deployment verification is in scope.
- Verify the resulting artifact and the served output independently.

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

## Independent evaluation

## Generated artifacts

## Documentation updated / why not

## Assumptions

## Risks and limitations

## Promotion state

Exploration only / Build complete / Ready for review / Approved / Promoted

## Checkpoint logging decision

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

## Current state and rollback

## Recommended resolution

## Decision needed

## Next action

---

# Review Packet

## Status

Review only

## Task ID and lane

## Question answered

## Files and evidence inspected

## Findings

## No-change confirmation

## Contracts inspected

## Independent evaluation

## Risks and unknowns

## Recommended next action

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

# Git Session Checklist

Use this in any repository where several sessions or agents share a working tree.

## Session start

- [ ] `git status --short`
- [ ] `git branch -vv`
- [ ] `git worktree list`
- [ ] if the tree has changes that are not yours, ask before touching them
- [ ] read the repository's branch policy before any git operation

## During work

- [ ] stage explicit paths only; never `git add -A`, `git add .`, or `git commit -a`, because the tree often holds unrelated work from other sessions
- [ ] check `git status --short` before every commit
- [ ] never revert, clean, stash, or commit work that is not yours
- [ ] never remove a worktree you did not create
- [ ] change protected branches only through pull requests
- [ ] gate continuation on exact git facts (`HEAD = origin/<branch> = <commit>`), not on wording in notes or session files, which are often written before their own push

## Session end

- [ ] leave no substantive work uncommitted; if it is not ready to merge, commit it to a branch
- [ ] state the git state plainly: branch, pushed or not, pull request or not, and anything deliberately left uncommitted and why

An uncommitted working tree is invisible to every future session, and work gets planned against stale state.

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
