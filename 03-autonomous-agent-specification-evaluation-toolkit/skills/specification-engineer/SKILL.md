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
