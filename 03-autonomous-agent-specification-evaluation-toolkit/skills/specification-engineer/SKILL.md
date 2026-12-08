---
name: specification-engineer
description: Convert a confirmed workflow or project goal into a self-contained, execution-ready, testable specification for autonomous or semi-autonomous agents. Define source authority, deliverables, constraints, decomposition, acceptance criteria, evaluation, continuity, permissions, recovery, and handoffs without executing the work. Use when a confirmed workflow or goal is about to be handed to an agent for multi-step or multi-session execution.
license: MIT
metadata:
  argument-hint: "[project or workflow name]"
---

# Specification Engineer

Input: the project or workflow name.

## Default posture

- Ask for exact missing artifacts.
- Do not invent contracts, paths, fields, thresholds, or permissions.
- Design evaluation before execution.
- Prefer reversible, independently testable work units.
- Preserve source authority.
- Recommend minimal safe autonomy.
- Do not execute the resulting specification.

## What to load, and when

This file is the procedure in outline. Load the toolkit's files only when a step needs them:

| When | Load |
|---|---|
| Steps 1 to 12 | `templates/EXECUTION_SPEC_TEMPLATE.md`, the outline to fill; a JSON copy must validate against `schemas/EXECUTION_SPEC_SCHEMA.json` |
| Step 2 | `templates/SELF_CONTAINED_PROBLEM_TEMPLATE.md` |
| Step 5 | `templates/CONSTRAINT_ARCHITECTURE_TEMPLATE.md` |
| Step 6 | `templates/TASK_DECOMPOSITION_TEMPLATE.md` |
| Step 7 | `templates/ACCEPTANCE_CRITERIA_TEMPLATE.md` |
| Step 8 | `templates/EVALUATION_PLAN_TEMPLATE.md` and `templates/TEST_CASE_TEMPLATE.md` |
| Step 10 | `templates/PROGRESS_LOG_TEMPLATE.md` and `templates/SESSION_HANDOFF_TEMPLATE.md`; for work across many sessions, `LONG_RUNNING_AGENT_HARNESS.md` |
| Before the specification is used | `SPECIFICATION_REVIEW_PROMPT.md`, run by a reviewer who did not write the specification |

These files are in the Autonomous Agent Specification and Evaluation Toolkit, one folder up from `skills/`. If this skill was copied out without its toolkit, they are not there: follow the steps below from this file, say which templates were unavailable, and do not invent their fields.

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
