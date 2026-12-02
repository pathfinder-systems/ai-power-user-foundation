# Paste-Ready Specification Review Prompt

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
