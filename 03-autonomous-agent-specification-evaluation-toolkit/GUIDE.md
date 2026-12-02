# Specification Engineering for Autonomous Agents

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

For work that spans many sessions, see `LONG_RUNNING_AGENT_HARNESS.md`: a feature list with pass flags, a progress file, a start script, and a fixed routine for each session.

## 9. Evaluation design

Design evaluation before execution.

- **Deterministic checks:** schemas, tests, calculations, files, links, hashes, status
- **Rubric checks:** clarity, usefulness, coherence, relevance
- **Independent review:** separate agent, human sample, external system
- **Outcome evaluation:** intended downstream effect occurred

Use normal, boundary, missing-data, conflicting-source, adversarial, and regression test cases.

To test the agent's behavior itself, such as whether it follows the instructions, keeps scope, and stops when it should, see `AGENT_BEHAVIOR_TESTS.md`.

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

As evidence grows, people move outward: from approving each step, to reviewing changes at a fixed review point, to writing the rules and checks that agents work within. People keep the important judgment calls. Toolkit 04's `VERIFICATION_FIRST_ENGINEERING.md` describes this in a large migration.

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
