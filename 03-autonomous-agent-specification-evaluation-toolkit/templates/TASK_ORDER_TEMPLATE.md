# Task Order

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

- Work in: `<absolute path>`, branch `<branch>` at `<commit>` (= origin, clean)
- Never touch: `<other worktrees or folders>`
- Stage explicit paths only.
- Standing permissions:

### Program state

### Inputs

- `<path>` (sha256 `<hash>` when exactness matters)

### Owner decisions

- `<YYYY-MM-DD>`: `<decision>`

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

- Packet type: completion / review (a blocker packet is always allowed when the work cannot proceed safely)
- Commit and push: `<exact instructions, or "do not commit">`
- Then STOP.
