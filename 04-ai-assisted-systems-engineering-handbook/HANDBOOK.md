# AI-Assisted Systems Engineering Handbook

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
- owner
- allowed scope
- out of scope / do not change
- source-of-truth artifacts
- unknowns requiring inspection
- risk
- approvals required
- stop conditions
- failure and recovery
- validation
- acceptance criteria
- independent reviewer, for the Promote lane and for high or critical risk
- required return packet: completion or review (a blocker packet is always allowed)

Do not guess through a material unknown. Inspect the artifact, request it, or label the work as a prototype.

The prose form is `templates/TASK_CONTRACT.md`; the JSON form for queues and gateways is `schemas/TASK_CONTRACT_SCHEMA.json`, version 2.0. The two carry the same fields, so a contract converted from one to the other keeps its approvals, stops, and recovery. A JSON contract without `schema_version` is version 1.0, which had no fields for those: treat it as granting no standing approvals, and get the missing fields from the owner before any step that would need them.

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

Before giving an agent a new tool, data source, or outbound channel, run the threat model in `AGENT_THREAT_MODEL.md`. When a written rule keeps being broken, enforce it with a permission rule or hook as described in `HOOKS_AS_ENFORCEMENT.md`.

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

Use both. Toolkit 03's `AGENT_BEHAVIOR_TESTS.md` explains how to build and run behavior tests.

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
| Migration, rewrite, or provider change | shadow comparison against the old system |

A passing test matters only when it proves the behavior that matters.

When agents generate most of the code, verification becomes the bottleneck. For migrations and rewrites, use the old system as the reference; see `VERIFICATION_FIRST_ENGINEERING.md`. When agents write or edit tests, apply `checklists/TEST_INTEGRITY.md`.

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

Check saved packets with `tools/template_check.py`, which reports missing sections, empty sections, undecided choices, values that are not one of a field's listed choices (in a section's first line or a table cell), unticked checklists, decisions without exactly one box ticked, leftover TBD or TODO placeholders, and possible secrets. HTML comments outside code do not count as content, and neither do lines that show no letter or digit, such as an empty link; a comment marker inside `code` is shown as written. A code block is an example: a heading, tick, choice, placeholder, or table in it is not a section or a decision, and it ends only at a fence like the one that opened it, written at most three spaces in, as a heading is; a packet wrapped in one code block, one that closes after the packet's last text or never closes, is read as if it were not, while a fence that closes sooner is an example like any other, and so are two such blocks one after the other. A line four spaces or a tab in may be code, so a tick, a choice, or a table row there decides nothing. Placeholders are read as Markdown shows them, left to right and a paragraph's lines together: a placeholder all in one code span that opens and closes on one line is an example, while code that holds only part of one is read with the letters around it, a link is its text, an image is not words, and no mark or zero-width character between or beside its letters hides one, in any mix, so `T**B**D`, `T_B_D`, `p*TBD`, and `p*T**B**D` are placeholders, in quotation marks or not, and in the title and the lines above the first section as well; a section, a table cell, or a line that is a placeholder and nothing else is one in `code` too. What decides a packet must be written so the checker reads it exactly as GitHub shows it: the first line is a title written with one `#`; a choice is one line of plain words with nothing else in its paragraph, and no later paragraph shows another choice alone, in bold or not; a section's heading or label, a table's header, and a row the template labels are written exactly as the template writes them, in plain words, and one that may be read as the template's and is not, such as `St**at**us`, `Status###`, ``St`at`us (old)``, or a line that is only `Status` or starts `Status - Blocked` or `Status=Blocked`, fails, while a name in small letters in a wrapped sentence, with no colon right after it, or in a setting such as `status=200` is the writer's own words; where the template's table takes a choice, a section that holds a table holds that one with its header row, and one above the first section stays; a heading is written with `#`s at the start of its line, not made by a line of `-` under text or put inside a quote or a list item, and a section's label starts its line, not right after a line of text, a list item, or a quote; a decision is ticked as `- [x] label`, and each of its items keeps the template's label exactly; every box is written `- [ ] label` or `- [x] label` at the start of its line, its label on that line, in a section, and a section with boxes holds no line indented outside code, and no rule; no line, in code or not, holds a no-break or other unusual space or a control character; and outside code there is no HTML, `<` before anything but a space, character reference, emoji code, web address written bare with a backtick or bracket in it, comment beside other text, link inside a link, link whose path or title runs onto the next line or holds a bracket or a backtick, image whose description holds a bracket, a backtick, a `<`, or a backslash, fence that does not start its line, table row that does not start and end with `|`, line that starts with `|` but is in no table, table without a delimiter row matching its header, or row wider than its header. In `--complete` mode anything else fails, with a message saying how to write it; refusing unusual Markdown is by design. The checker promises to catch ordinary mistakes, not to read all Markdown as GitHub does, so one arranged on purpose to look different can still pass; `HOOKS_AS_ENFORCEMENT.md`, section 6, lists its known limits. A heading or label names a section only when its name is spaced with spaces and tabs, not a no-break space. Its default draft mode fails only on missing sections and secrets. Run it with `--complete` before a packet counts as finished; in that mode every gap fails.

## 23. Durable repository guidance

Keep concise project rules in `AGENTS.md`, `CONTRIBUTING.md`, or an equivalent owner document.

Include layout, build and test commands, architecture rules, contract safety, security constraints, high-risk areas, documentation expectations, definition of done, and return format.

Every durable rule should prevent a realistic failure.

Keep one canonical instruction file, usually `AGENTS.md`, and have tool-specific files point to it instead of copying it. `templates/AGENTS_MD_TEMPLATE.md` is a starting point. Toolkit 02's `INSTRUCTION_FILES.md` covers pointers, nested files, size, and linting.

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
13. When generation is cheap, build verification first.
