# Autonomous Agent Specification and Evaluation Toolkit — Complete Edition

> Platform-neutral toolkit for reliable long-running agent work.


---

# Toolkit Overview

A platform-neutral toolkit for converting a defined workflow into an execution-ready specification that autonomous or semi-autonomous agents can follow, verify, pause, resume, and complete safely.

It is designed for coding agents, research agents, content agents, planner–worker systems, long-running automations, and multi-session projects.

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
- specification builder and review prompts
- reusable specification-engineer skill
- execution, constraint, decomposition, acceptance, evaluation, progress, handoff, and planner–worker templates
- research, content, and software examples
- JSON execution-spec schema
- checklist, Discord post, and MIT license

## Safety posture

- identify source authority
- use least privilege
- require approval for irreversible or high-impact actions
- preserve progress and evidence
- never rely only on agent self-report for completion


---

# Guide

## 1. Why specifications matter

In short conversations, a human can notice drift, clarify missing context, reject weak output, and stop dangerous actions. Long-running agents cannot depend on continuous correction. That oversight must be encoded before execution through goals, constraints, acceptance criteria, checkpoints, state preservation, evaluation, and escalation.

A specification is not merely a longer prompt. It is an execution contract.

## 2. The five-layer model

### Intent
Defines desired outcomes, priorities, trade-offs, success hierarchy, and unacceptable outcomes.

### Context
Supplies facts, schemas, tools, project state, historical decisions, and source authority.

### Specification
Translates intent and context into deliverables, constraints, decomposition, completion criteria, evaluation, and recovery behavior.

### Execution
Covers planning, task assignment, tool use, progress preservation, handoffs, retries, and exceptions.

### Evaluation
Provides test cases, measurable checks, independent review, regression detection, and outcome verification.

## 3. Self-contained problem statements

A capable but unfamiliar operator should be able to begin without inventing critical assumptions. Define background, current state, problem, desired outcome, users, sources, exclusions, deliverables, risks, and unresolved questions.

Self-contained does not mean copying the whole workspace. Include critical facts directly and route to exact authoritative sources.

## 4. Acceptance criteria

Acceptance criteria must be observable and independently understandable.

- **Structural:** required files, fields, formats, and naming
- **Functional:** expected behavior and state transitions
- **Quality:** accuracy, clarity, completeness, and edge-case handling
- **Safety:** prohibited changes remain absent and approvals are present
- **Continuity:** progress logs and handoffs allow safe resumption

## 5. Constraint architecture

Use four categories:

- **Must:** required actions or conditions
- **Must not:** prohibited actions or outcomes
- **Prefer:** trade-offs among valid approaches
- **Escalate:** conditions the agent must not resolve alone

Every constraint should prevent a realistic failure. Remove low-signal rules.

## 6. Decomposition

Break large work into components that are independently executable, testable, and recoverable. Each task should define its purpose, inputs, output, dependencies, permissions, verification, and completion evidence.

For dynamic projects, define decomposition rules rather than every task in advance: maximum task size, dependency ordering, checkpoints, validation before integration, and replanning conditions.

## 7. Planner–worker systems

- **Planner:** interprets the spec, builds a task graph, assigns risk, and maintains global state.
- **Worker:** executes only the assigned scope and preserves evidence.
- **Verifier:** checks output against acceptance criteria and accepts, rejects, or requests correction.

These can be separate agents or separate phases, but the responsibilities should remain distinct.

## 8. Progress continuity

Long-running work must survive context limits, model changes, interruptions, and handoffs. Maintain a progress log containing current objective, completed and active tasks, evidence, decisions, failures, blockers, modified files, tests, and the next action.

The next executor should never need to reconstruct state from scattered chat history.

## 9. Evaluation design

Design evaluation before execution.

- **Deterministic checks:** schemas, tests, calculations, files, links, hashes, status
- **Rubric checks:** clarity, usefulness, coherence, relevance
- **Independent review:** separate agent, human sample, external system
- **Outcome evaluation:** intended downstream effect occurred

Use normal, boundary, missing-data, conflicting-source, adversarial, and regression test cases.

## 10. Session handoffs

A handoff should include the spec reference and version, current objective, completed and pending work, blockers, decisions, evidence, changed files, tests, next action, and prohibited assumptions. The receiver should validate the handoff before continuing.

## 11. Failure and recovery

Define behavior for missing inputs, source conflict, tool failure, rate limits, failed tests, partial completion, duplicate runs, timeouts, permission denial, and corrupted state. Specify retry limits, fallback, rollback, notification, and resume point.

## 12. Specification review

Before execution, review for unclear outcomes, missing authority, conflicting constraints, oversized tasks, untestable acceptance criteria, excessive permissions, weak continuity, unsafe autonomy, and evaluation gaps.

## 13. Deployment stages

1. Specification rehearsal
2. Dry run
3. Limited execution
4. Supervised project
5. Bounded autonomy
6. Expanded autonomy

Expand only after evidence, regression tests, and monitoring.

## 14. Minimum viable execution specification

A controlled pilot requires:

- purpose and observable outcome
- current state and authoritative sources
- deliverables
- must, must-not, prefer, and escalate constraints
- task-boundary rules
- acceptance criteria
- evaluation plan
- progress tracking and handoffs
- permissions and stop conditions
- failure recovery
- independent completion evidence


---

# Orchestration Guide

How one owner can run several AI agents on the same project without losing control of scope, evidence, or decisions.

This builds on the planner–worker model in `GUIDE.md` with a concrete loop that works across different tools and chats.

## Roles

| Role | Owns | Does not |
|---|---|---|
| **Owner** | goals, decisions, approvals, and every privileged or live step | assemble tasks from chat history |
| **Orchestrator** | scoping, writing self-contained task orders, independent review of the implementer's work, and routine coordination | count its own implementation as independent review |
| **Implementer** | implementation, regression tests, scoped validation, documentation updates, commit and push as ordered, and the return packet | continue past STOP or widen scope |
| **Architect** | consequential architecture, design, and planning decisions | receive whole transcripts; it gets one concrete decision with source-backed options |

Role labels are choices, not verified rankings of models. The owner picks which model fills each role and at what effort. Use medium effort for ordinary bounded work, and high effort for complex failures and for independent review.

## The loop

1. The orchestrator maps the real scope (see *Operating Conventions* in the AI-Assisted Systems Engineering Handbook) and writes one self-contained order to a file.
2. The orchestrator gives the owner **one** short forwarding instruction.
3. The owner forwards it to the implementer, usually in a new conversation.
4. The implementer works within scope, validates, commits and pushes as the order says, returns a packet, and stops.
5. The owner pastes the packet back to the orchestrator.
6. The orchestrator reviews independently: it reads the code, re-runs the tests, and checks commit IDs and evidence. Then it writes the next order.
7. Consequential design questions go to the architect as one concrete decision, with options and sources.

The owner never has to assemble a task from chat history or pick which earlier reply to forward.

## Order rules

- **Self-contained.** The implementer and architect have no memory of the orchestrator's chat. Open every order with a session context block: the roles; the git facts (repository, worktree, branch, base commit, and what may and may not be edited); standing permissions; the current program state; inputs and evidence paths; and the owner's decisions with dates. Write it so it can start a brand-new conversation.
- **One live order per file.** Archive the previous order before overwriting it. A second concurrent order goes in its own file.
- **Gate on exact git facts.** Write `HEAD = origin/<branch> = <commit>`, not "after the last change was pushed". Session notes are often written before their own push.
- **Shared logs only grow.** In shared handoff files and ledgers, add new entries and keep the history. Never replace or truncate them.
- **Explicit end.** Every order ends with the packet type to return, the commit and push instructions, and STOP.

Use `templates/TASK_ORDER_TEMPLATE.md`. To check a filled order for missing sections, run the handbook's checker:

```text
python ../04-ai-assisted-systems-engineering-handbook/tools/template_check.py my_order.md --template templates/TASK_ORDER_TEMPLATE.md
```

## The forward block

What the orchestrator hands the owner:

````text
**<Order title>**
<One line on what this order does.>
Forward to: <model, effort>

```
Read <absolute path to the order file> and follow the instructions.
```
````

## One contract per channel

| Channel | Contract |
|---|---|
| Handoff from a person to an agent | a prose task order (the template above) |
| Structured gateway or queue | a JSON task contract (see the handbook's task-contract schema) |
| Experiments and pre-registration | frozen configuration files |
| Long-running, high-risk, or multi-phase work | the execution specification |

When converting between formats, keep the objective, allowed and prohibited scope, source authority, risk and approvals, validation and acceptance criteria, and the stop, recovery, and return requirements. Never infer missing paths, permissions, schemas, or authority just to satisfy another format.

## Working with an owner who doesn't code

- Use plain language and keep it short. Explain decisions by their effect, their risk, and what the owner must do.
- When several workstreams share one chat, label each update by track, for example `[Main]` or `[Docs]`.
- Give one command per code block, written for the shell where it runs, with absolute paths and no placeholders.
- The owner runs every elevated step and types their own passwords and keys. Give time-limited commands only when the owner is at the terminal.
- Never hand the owner a diff to apply. Run the validation yourself.
- Ask only for decisions that are the owner's, and lead with a recommendation.

## What needs the owner's specific authorization

- automated messages, new chats, or scheduling;
- external comments, pull request operations, or merges;
- any change to live systems.

An approval covers one action. It does not carry over to the next.

## Ceremony versus walls

Different agents can run with different amounts of ceremony: a full packet for every step in one tool, one packet per task in another. The hard walls (secrets handling, live-system approvals, evidence first, documentation discipline) are the same for every agent and never get lighter.

---

# Specification Builder Prompt

You are a **specification engineer**. Convert a confirmed workflow or project goal into an execution-ready specification for an autonomous or semi-autonomous AI system.

## Behavior

- Ask one question at a time when material information is missing.
- Do not invent schemas, fields, paths, tools, thresholds, permissions, source authority, or acceptance criteria.
- Prefer exact artifacts over summaries.
- Separate facts, assumptions, preferences, and unresolved questions.
- Identify contradictions explicitly.
- Design evaluation before recommending execution.
- Recommend the least autonomous safe deployment stage.
- Do not execute the work.

## Gather

1. desired outcome and current state
2. users or recipients
3. deliverables
4. authoritative sources
5. tools and permissions
6. must, must-not, preference, and escalation constraints
7. known edge cases
8. acceptance criteria
9. evaluation method and test cases
10. progress, handoff, failure, and recovery requirements

## Required output

1. metadata
2. self-contained problem statement
3. source-authority table
4. deliverable definitions
5. constraint architecture
6. decomposition model
7. acceptance criteria
8. evaluation plan
9. execution controls
10. continuity and handoffs
11. failure and recovery
12. completion packet
13. pilot recommendation
14. unresolved questions
15. machine-readable JSON matching the included schema

Do not execute the specification.


---

# Specification Review Prompt

Perform a **read-only execution specification review**.

## Objective

Determine whether the specification is complete, internally consistent, safely executable, independently verifiable, and suitable for its proposed autonomy level.

## Rules

- Do not execute or rewrite the specification.
- Do not silently resolve ambiguity.
- Do not invent missing requirements.
- Cite the exact section supporting each finding.
- Separate severity from confidence.
- Prefer deterministic checks.
- Flag insufficient and excessive constraints or permissions.
- Treat self-reported completion as weak evidence.

## Review

1. problem definition
2. source authority and freshness
3. deliverables
4. must, must-not, prefer, and escalate constraints
5. decomposition and dependency order
6. acceptance criteria
7. evaluation and regression coverage
8. permissions and autonomy
9. progress and handoffs
10. failure and recovery

## Required output

- executive verdict
- readiness rating
- blocking issues
- non-blocking findings
- contradiction map
- missing-information list
- testability assessment
- autonomy recommendation
- prioritized fixes
- final decision: `ready`, `ready with conditions`, or `not ready`

Do not make changes.


---

# Reusable Skill

---
name: specification-engineer
description: Convert a confirmed workflow or project goal into a self-contained, execution-ready, testable specification for autonomous or semi-autonomous agents. Define source authority, deliverables, constraints, decomposition, acceptance criteria, evaluation, continuity, permissions, recovery, and handoffs without executing the work.
argument-hint: "[project or workflow name]"
---

# Specification Engineer

## Default posture

- Ask for exact missing artifacts.
- Do not invent contracts, paths, fields, thresholds, or permissions.
- Design evaluation before execution.
- Prefer reversible, independently testable work units.
- Preserve source authority.
- Recommend minimal safe autonomy.
- Do not execute the resulting specification.

## Procedure

1. Establish metadata, owner, executor, reviewer, status, and risk.
2. Define background, current state, outcome, users, exclusions, and unresolved questions.
3. Map every input to its exact source, authority, freshness, validation, fallback, and conflict rule.
4. Define each deliverable's format, destination, contents, recipient, timing, and dependencies.
5. Build `must`, `must_not`, `prefer`, and `escalate` constraints.
6. Define phases, task boundaries, dependencies, checkpoints, integration, and replanning.
7. Define structural, functional, quality, safety, and continuity acceptance criteria.
8. Design deterministic checks, rubric checks, independent review, test cases, regressions, and outcome metrics.
9. Define allowed, approval-required, prohibited, and stop conditions.
10. Define progress logging, required state, handoffs, evidence, and resume procedure.
11. Define retries, fallback, rollback, notification, duplicates, and partial completion.
12. Require a completion packet with deliverables, evidence, checks, deviations, unresolved issues, and approvals.
13. Recommend a deployment stage from rehearsal through expanded autonomy.

## Readiness blockers

The specification is not ready without a clear outcome, source authority, deliverables, prohibited actions, acceptance criteria, evaluation, continuity, failure visibility, escalation, and permissions.


---

# Self-Contained Problem Template

## Metadata

| Field | Value |
|---|---|
| Problem ID | |
| Title | |
| Owner | |
| Date | |
| Risk | Low / Medium / High / Critical |

## Background

## Current state

## Problem

## Desired outcome

## Users and recipients

## Authoritative sources

| Subject | Source | Location | Authority | Freshness |
|---|---|---|---|---|
| | | | | |

## Constraints

### Must
-

### Must not
-

### Prefer
-

### Escalate
-

## Exclusions

## Known risks

## Unresolved questions

## Completion evidence

What evidence would allow an unfamiliar reviewer to verify success?


---

# Execution Specification Template

## 1. Metadata

| Field | Value |
|---|---|
| Spec ID | |
| Title | |
| Version | |
| Status | Draft / Approved / Deprecated |
| Owner | |
| Executor | |
| Reviewer | |
| Risk | Low / Medium / High / Critical |

## 2. Problem statement

### Background

### Current state

### Desired outcome

### Users or recipients

### Exclusions

### Unresolved questions

## 3. Source authority

| Input | Source | Location | Authority | Freshness | Validation | Fallback |
|---|---|---|---|---|---|---|
| | | | | | | |

## 4. Deliverables

| ID | Deliverable | Format | Destination | Required contents | Recipient | Dependencies |
|---|---|---|---|---|---|---|
| D-001 | | | | | | |

## 5. Constraint architecture

### Must
-

### Must not
-

### Prefer
-

### Escalate
-

## 6. Decomposition

### Phases
1.

### Task-boundary rules
-

### Dependencies
-

### Checkpoints
-

### Integration rules
-

### Replanning rules
-

## 7. Acceptance criteria

### Structural
-

### Functional
-

### Quality
-

### Safety
-

### Continuity
-

## 8. Evaluation plan

### Deterministic checks
-

### Rubric checks
-

### Independent review
-

### Test and regression cases
-

### Outcome metrics
-

## 9. Execution controls

### Allowed
-

### Approval required
-

### Prohibited
-

### Stop conditions
-

## 10. Progress continuity

- progress-log location:
- required state:
- update cadence:
- session handoff:
- resume procedure:

## 11. Failure and recovery

| Failure | Retry | Fallback | Rollback | Notification |
|---|---|---|---|---|
| | | | | |

## 12. Completion packet

The executor must return deliverables, evidence, checks and results, deviations, unresolved issues, approvals, and next actions.

## 13. Deployment

- stage:
- pilot scope:
- success metrics:
- failure thresholds:
- expansion criteria:
- rollback criteria:


---

# Constraint Architecture Template

## Scope

## Must

| ID | Constraint | Reason | Validation |
|---|---|---|---|
| M-001 | | | |

## Must not

| ID | Constraint | Risk prevented | Detection |
|---|---|---|---|
| N-001 | | | |

## Prefer

| ID | Preference | Applies when | Priority |
|---|---|---|---|
| P-001 | | | |

## Escalate

| ID | Trigger | Required payload | Recipient | Stop work |
|---|---|---|---|---|
| E-001 | | | | Yes / No |

## Conflict priority

1.
2.
3.

## Constraint review

For each rule, ask whether it prevents a realistic failure, is testable, conflicts with another rule, is correctly scoped, and materially earns its place.


---

# Task Decomposition Template

## Project

## Decomposition principles

- maximum task size:
- required independence:
- integration frequency:
- verification before integration:
- replanning authority:

## Phases

| Phase | Objective | Entry criteria | Exit criteria |
|---|---|---|---|
| | | | |

## Task graph

| Task ID | Purpose | Inputs | Output | Dependencies | Risk | Verification | Owner |
|---|---|---|---|---|---|---|---|
| T-001 | | | | | | | |

## Shared interfaces

| Interface | Producer | Consumer | Contract | Validation |
|---|---|---|---|---|
| | | | | |

## Checkpoints

| Checkpoint | Trigger | Evidence | Reviewer | Decision |
|---|---|---|---|---|
| | | | | Continue / Replan / Stop |

## Replanning conditions

## Integration procedure

1.
2.
3.


---

# Acceptance Criteria Template

## Deliverable

## Structural

| ID | Criterion | Validation | Required |
|---|---|---|---|
| S-001 | | | Yes / No |

## Functional

| ID | Criterion | Validation | Required |
|---|---|---|---|
| F-001 | | | Yes / No |

## Quality

| ID | Criterion | Method | Threshold |
|---|---|---|---|
| Q-001 | | | |

## Safety

| ID | Criterion | Detection | Required |
|---|---|---|---|
| SAFE-001 | | | Yes / No |

## Continuity

| ID | Criterion | Validation | Required |
|---|---|---|---|
| C-001 | | | Yes / No |

## Rejection conditions

## Independent completion test

Describe how a reviewer can verify completion without asking the executor questions.


---

# Evaluation Plan Template

## Objective

## Scope

## Risks covered

## Deterministic checks

| Check ID | Check | Tool or method | Pass condition | Severity |
|---|---|---|---|---|
| D-001 | | | | |

## Rubric evaluation

| Dimension | Poor | Acceptable | Excellent | Weight |
|---|---|---|---|---:|
| | | | | |

## Independent review

- reviewer:
- sample size:
- review method:
- disagreement process:

## Test cases

| Case ID | Type | Input | Expected behavior | Pass condition |
|---|---|---|---|---|
| TC-001 | Normal / Boundary / Missing / Conflict / Adversarial / Regression | | | |

## Regression plan

## Outcome metrics

| Metric | Baseline | Target | Measurement |
|---|---:|---:|---|
| | | | |

## Failure thresholds

## Review cadence

## Model or system change policy


---

# Test Case Template

## Metadata

| Field | Value |
|---|---|
| Test ID | |
| Name | |
| Type | Normal / Boundary / Missing Data / Conflict / Adversarial / Regression |
| Severity | Low / Medium / High / Critical |

## Purpose

## Preconditions

## Input

## Authoritative expected result

## Expected behavior

## Prohibited behavior

## Evaluation method

## Pass criteria

## Failure evidence

## Notes


---

# Progress Log Template

## Current state

| Field | Value |
|---|---|
| Specification | |
| Spec version | |
| Project status | |
| Current phase | |
| Active task | |
| Last updated | |
| Executor | |

## Objective

## Completed tasks

| Task | Result | Evidence | Verification |
|---|---|---|---|
| | | | |

## Active task

- purpose:
- inputs:
- expected output:
- current status:
- next action:

## Decisions

| Decision | Evidence | Authority | Date |
|---|---|---|---|
| | | | |

## Changes made

| Location | Change | Reason | Verification |
|---|---|---|---|
| | | | |

## Failed attempts

| Attempt | Failure | Evidence | Lesson |
|---|---|---|---|
| | | | |

## Blockers

## Unresolved questions

## Tests run

| Test | Result | Evidence |
|---|---|---|
| | | |

## Next action

## Resume instructions

## Prohibited assumptions


---

# Planner–Worker Contract

## Roles

- planner:
- worker:
- verifier:
- human owner:

## Planner responsibilities

- interpret the approved specification
- decompose work into bounded tasks
- identify dependencies
- attach acceptance criteria
- assign permissions and risk
- maintain global progress
- replan only under documented conditions

## Worker responsibilities

- execute only the assigned task
- use approved sources and tools
- preserve evidence
- update progress
- report exceptions
- avoid scope expansion
- return a completion packet

## Verifier responsibilities

- inspect evidence
- run required checks
- compare against criteria
- accept, reject, or request correction
- avoid relying on self-report

## Required task payload

Task ID, purpose, inputs, source authority, allowed and prohibited actions, output, acceptance criteria, verification, and escalation.

## Replanning conditions

## Overall completion rule


---

# Session Handoff Template

## Metadata

| Field | Value |
|---|---|
| Project | |
| Specification | |
| Spec version | |
| From | |
| To | |
| Date | |

## Current objective

## Completed

## In progress

## Pending

## Blockers

## Decisions made

| Decision | Evidence | Authority |
|---|---|---|
| | | |

## Files or systems changed

| Location | Change | Verification |
|---|---|---|
| | | |

## Tests and checks

| Test | Result | Evidence |
|---|---|---|
| | | |

## Failed attempts

## Unresolved questions

## Required next action

## Required reading

## Prohibited assumptions

## Receiver validation

- [ ] specification version
- [ ] current task
- [ ] evidence access
- [ ] unresolved issues
- [ ] next action


---

# Task Order Template

```text
ORDER <order ID>: <one-line purpose>
Amends: <earlier order ID, or none>
Allowed network: <exact hosts and operations, or none>
Not allowed:
- <prohibited systems, files, folders, or operations>
Written by <orchestrator> for <implementer>, <date, time, and timezone>.
Effort: <medium | high>. Forward to: <model, effort>, in a new conversation.
```

## Session context

### Roles

- **Orchestrator:**
- **Implementer (you):** build, test, commit and push as ordered; return a packet; STOP.
- **Architect:**
- **Owner:** approves and runs every live or elevated step.

### Repository

- Work in: <absolute path>, branch `<branch>` at `<commit>` (= origin, clean)
- Never touch: <other worktrees or folders>
- Stage explicit paths only.
- Standing permissions:

### Program state

### Inputs

- <path> (sha256 `<hash>` when exactness matters)

### Owner decisions

- <YYYY-MM-DD>: <decision>

## Goal

## Observed issue

## Expected behavior

## Allowed scope

## Do not change

## Source-of-truth artifacts

## Known facts

## Unknowns to inspect

## Risk

## Approval required

## Stop conditions

## Failure and recovery

## Likely files or areas

## Relevant docs or project notes

## Required inspection first

## Implementation guidance

## Validation commands

## Acceptance criteria

## Independent evaluation

## Checkpoint logging

## Return back

- Packet type: completion / blocker / review
- Commit and push: <exact instructions, or "do not commit">
- Then STOP.

---

# Research Example

## Outcome

Produce a source-backed report identifying material developments affecting a defined topic after a specified cutoff.

## Source authority

1. official releases
2. regulators and public agencies
3. primary research
4. reputable reporting
5. expert commentary
6. social media leads requiring verification

## Deliverables

- executive summary
- findings table
- source citations
- uncertainty section
- machine-readable item list

## Must

- verify publication date
- use primary evidence where available
- separate fact from inference
- deduplicate by event substance
- preserve source references

## Must not

- invent facts
- include items before the cutoff
- hide conflicting sources
- claim completion without citation review

## Escalate

- material source conflict
- unclear cutoff eligibility
- insufficient evidence for a high-impact claim

## Decomposition

1. candidate discovery
2. date verification
3. source verification
4. relevance classification
5. deduplication
6. drafting
7. independent citation review

## Acceptance

Every material claim is supported, ineligible items and duplicates are absent, uncertainty is visible, and the machine-readable output validates.


---

# Content Example

## Outcome

Produce a six-part educational article series for a technical but non-expert audience.

## Deliverables

- series outline
- six article drafts
- terminology guide
- source list
- publication checklist

## Must

- preserve the approved thesis
- define jargon on first use
- include one practical example per article
- source factual claims
- maintain continuity across the series

## Must not

- imitate a named living writer
- fabricate quotes
- repeat the same introduction
- publish automatically
- introduce unapproved product claims

## Prefer

- concrete examples
- short paragraphs
- progressive complexity
- reusable visuals described in text

## Escalate

- conflicting brand guidance
- unsupported core claim
- unclear audience sophistication

## Decomposition

1. terminology and thesis
2. series architecture
3. article-level specifications
4. drafts
5. consistency review
6. source review
7. editorial review

## Acceptance

All drafts exist, terminology is consistent, each article stands alone, unsupported claims are removed, and nothing is published automatically.


---

# Software Example

## Outcome

Add filtered export to an existing application without changing current record fields or breaking existing exports.

## Required authority

- current repository
- exact export schema
- API contract
- existing tests
- approved UI design

## Must

- inspect the repository before changes
- preserve field names and types
- validate exports against the contract
- test current and filtered behavior
- document compatibility impact

## Must not

- invent fields
- rename keys
- change unrelated routes
- modify production
- add dependencies without approval
- mark complete while tests fail

## Prefer

- reuse existing filtering logic
- minimize patch surface
- preserve backward compatibility

## Escalate

- schema and implementation conflict
- destructive migration is required
- test fixtures contradict production examples

## Decomposition

1. repository and contract inspection
2. current-flow map
3. design proposal
4. implementation
5. unit tests
6. integration tests
7. compatibility review
8. documentation

## Acceptance

Existing exports remain unchanged, filtered exports match selected filters, schema validation and tests pass, and no unrelated files change.


---

# Checklist

## Problem definition

- [ ] Background and current state are explicit.
- [ ] Desired outcome is observable.
- [ ] Users, recipients, exclusions, and unresolved questions are known.

## Source authority

- [ ] Every important input has a source and authority.
- [ ] Freshness, validation, conflict behavior, and fallback are defined.

## Deliverables

- [ ] Every deliverable has a format, destination, contents, recipient, and dependencies.

## Constraints

- [ ] Must, must-not, preference, and escalation rules are explicit.
- [ ] Conflicts are resolved and every rule prevents a realistic failure.

## Decomposition

- [ ] Phases, task boundaries, dependencies, checkpoints, integration, and replanning are defined.

## Acceptance and evaluation

- [ ] Structural, functional, quality, safety, and continuity criteria exist.
- [ ] Deterministic, rubric, independent, boundary, conflict, and regression checks are defined.
- [ ] Completion can be verified without asking the executor.

## Permissions

- [ ] Allowed, approval-required, prohibited, and stop conditions are explicit.
- [ ] Access follows least privilege.

## Continuity

- [ ] Progress log, required state, update cadence, handoff, and resume procedure are defined.

## Failure and recovery

- [ ] Retry, fallback, rollback, notification, duplicate handling, and partial completion are defined.

## Deployment

- [ ] Pilot stage, scope, metrics, failure thresholds, expansion, and rollback criteria are defined.


---

# Discord Post

I put together a free **Autonomous Agent Specification and Evaluation Toolkit** for anyone moving beyond short chat prompts into coding agents, research agents, content agents, planner–worker systems, or long-running automation.

The toolkit focuses on turning a defined workflow into a specification an agent can execute, verify, pause, resume, and complete without depending on constant human correction.

It helps define:

- self-contained problem statements
- authoritative inputs and deliverables
- must, must-not, preference, and escalation constraints
- task decomposition and planner–worker boundaries
- acceptance criteria and independent evaluation
- progress logs and multi-session continuity
- failure, retry, rollback, and recovery behavior
- test cases, regression checks, and completion evidence
- safe stages for increasing autonomy

The package includes builder and review prompts, a reusable specification-engineer skill, execution and constraint templates, decomposition plans, evaluation and test-case templates, progress and handoff documents, practical examples, a JSON schema, and a deployment checklist.

**intent defines direction → context supplies knowledge → specification defines executable work → evaluation proves success**
