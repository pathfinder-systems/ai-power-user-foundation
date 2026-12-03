# Reusable Engineering Harness

## Operating principle

Work in three trust lanes:

1. **Explore** — isolated, reversible, assumption-labeled.
2. **Build** — implemented against verified contracts.
3. **Promote** — trusted use only after evidence and approval.

## Required task contract

Define:

- objective
- lane
- owner
- allowed scope
- do not change
- source-of-truth artifacts
- material unknowns
- risks
- approvals required
- stop conditions
- failure and recovery
- validation
- acceptance criteria
- independent reviewer, when promoting or at high risk
- required return packet

## Implementation loop

1. inspect current state
2. identify governing contracts
3. state intended change
4. choose the smallest viable implementation
5. implement within scope
6. validate locally
7. inspect integration and likely regressions
8. record evidence
9. stop rather than silently expand scope

## Default constraints

### Must

- inspect before editing
- preserve verified contracts
- validate affected behavior
- report exact changes
- disclose checks not run
- preserve continuity

### Must not

- invent fields, routes, schemas, paths, keys, permissions, or fallbacks
- expose secrets
- hide failures
- broaden scope silently
- deploy or perform irreversible actions without approval
- claim completion without evidence

### Prefer

- minimal reversible changes
- existing dependencies
- explicit errors
- modular ownership
- deterministic checks
- structured tools over raw shell

### Escalate

- source conflict
- missing authority
- destructive migration
- production change
- security-sensitive action
- ambiguous recipient
- unavailable rollback

## Completion

Return a completion packet, blocker packet, or review packet. Prototype-only work returns a completion packet with the status Prototype Only. Never return unsupported “done.”
