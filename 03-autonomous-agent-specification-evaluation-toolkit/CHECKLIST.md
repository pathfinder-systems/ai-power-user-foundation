# Autonomous Agent Specification Checklist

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
