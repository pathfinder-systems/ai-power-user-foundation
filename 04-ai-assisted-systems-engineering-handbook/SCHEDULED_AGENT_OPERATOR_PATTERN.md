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
| outcome | completed / failed / skipped / busy |
| healthy | whether the action itself succeeded |
| coverage | processed, failed, and skipped counts |
| scope | what the action was allowed to touch on this run |
| duration | how long it ran |
| failure_category | a precise category whenever the run is not healthy |

Reserve `skipped` for dry runs, work that is already current, and runs with genuinely nothing to do.

Use `busy` when another run holds the lock. The run exits at once, without retrying or waiting, and reports healthy, because nothing went wrong yet. One busy run is normal overlap. Alert when busy repeats past a limit you set, for example three runs in a row, because then the earlier run is probably stuck. A busy run should exit with a distinct status code, so a scheduler can tell it apart from failed and skipped.

Four runs that must produce distinguishable receipts: an overlapping run (busy), a run with no work (skipped), a run missing a hard dependency (failed, not healthy), and a run that processed part of its work within bounds (completed, with coverage showing what is left).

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
