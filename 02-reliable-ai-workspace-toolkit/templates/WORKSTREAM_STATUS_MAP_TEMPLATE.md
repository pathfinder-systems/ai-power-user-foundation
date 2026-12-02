# Workstream Status Map

One authoritative page that says what each workstream is allowed to do right now. Keep it more current than any summary in an instruction file. When the two disagree, follow this map and correct the summary.

## Status values

- **active:** work is authorized and in progress
- **parked:** paused; nothing runs until explicitly reauthorized
- **research-only:** may produce evidence, never acts on live systems
- **killed:** stopped for cause; evidence is kept, and nothing restarts without a new decision
- **frozen:** contracts are locked: no re-run, re-sweep, threshold change, or contact with held-out data

## Main workstreams

| Workstream | Status | Allowed now | Blocked | Runtime switches and safety walls | Owner doc | Latest evidence | Next gate | Last verified |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## Side branches

Parallel or inactive work outside the main line, such as tooling, platform, integration, operations, or research.

| Branch | Type | Status | Owner doc | Next milestone | Last verified |
|---|---|---|---|---|---|
| | | | | | |

## Rules

1. Never carry safety assumptions, validators, runtime switches, permissions, evidence, or readiness conclusions from one workstream to another.
2. A switch that enables a risky action is off by default, named in this map, and needs explicit reauthorization.
3. Change a status only for an evidence-backed decision, milestone, gate, or ownership change. Record the date and who decided.
4. This map routes; it does not prove implementation. Current repository evidence and owner documents outrank stale text here.
5. Every completion packet states whether this map needs an update, and why.
