---
name: verified-change
description: Make one bounded change to a real software system under a task contract, validate it against the contract's acceptance criteria, and return a completion packet or a blocker packet with evidence. Inspect before editing, keep protected behavior unchanged and show that it is, and stop on material uncertainty. Use when an agent is asked to implement, fix, or migrate something in a codebase or a live system and the result must be reviewable before it is promoted.
license: MIT
metadata:
  argument-hint: "[task contract file, or the objective to write one for]"
---

# Verified Change

Input: the task contract, or the objective to write one for.

## Purpose

Turn a requested change into a bounded, validated, reviewable result, with evidence that it works and a record of what it deliberately left unchanged.

## Default posture

- Inspect before editing.
- Do not invent fields, routes, schemas, environment keys, paths, types, permissions, or fallbacks.
- Keep the change inside the contract's allowed scope, and preserve existing contracts unless the task authorizes changing them.
- A fix comes with a test that fails on the old code and passes on the new, with both runs shown.
- Report validation as it ran, with real counts, and say what was not run and why.
- No deploy, promotion, or irreversible step without approval.
- Stop on material uncertainty and return a blocker packet.

## What to load, and when

This file is the procedure in outline. Load the handbook's files only when a step needs them:

| When | Load |
|---|---|
| Before starting | `ENGINEERING_HARNESS.md`, for the lane the contract names: Explore, Build, or Promote |
| No contract yet | `templates/TASK_CONTRACT.md`; a JSON copy must validate against `schemas/TASK_CONTRACT_SCHEMA.json` |
| Before editing | `checklists/PRE_IMPLEMENTATION.md` |
| A change to a name that other files depend on | `CODE_GRAPH_WORKFLOW.md` |
| A change to a contract, schema, or API | `checklists/CONTRACT_CHANGE.md` |
| An agent wrote, ported, or edited tests | `checklists/TEST_INTEGRITY.md` |
| Finishing | `templates/COMPLETION_PACKET.md`, or `templates/BLOCKER_PACKET.md` when stopping; then `python tools/template_check.py <packet> --complete` |
| Before promotion | `checklists/PROMOTION_GATES.md`; promotion also needs an independent reviewer, which this agent cannot be |

These files are in the AI-Assisted Systems Engineering Handbook, one folder up from `skills/`. If this skill was copied out without its handbook, they are not there: follow the steps below from this file, return a packet with the sections named in step 8, or a blocker packet with the sections named under the stop conditions, say which files were unavailable, and do not invent their fields.

## Procedure

1. Read the contract: lane, objective, allowed scope, what not to change, source-of-truth artifacts, validation commands, and acceptance criteria. If any of these is missing, ask, or write the contract and get it approved, before editing.
2. Map the real scope: read the source-of-truth artifacts and every caller of what will change.
3. Write down the behavior that must not change, and how you will show that it did not.
4. For a fix, write the test that fails on the current code, and run it to see it fail.
5. Make the smallest change that meets the contract.
6. Run the contract's validation commands and the new test again, and record the exact counts.
7. Read your own diff against the contract: scope, protected behavior, generated files, and any assertion removed or loosened.
8. Return the completion packet, with these sections: status; task ID and lane; objective; result; files or components changed; behavior changed; behavior intentionally unchanged; contracts inspected; validation performed; validation not performed and why; independent evaluation; generated artifacts; documentation updated / why not; assumptions; risks and limitations; promotion state; checkpoint logging decision; rollback; human review required; next action. When stopping, return the blocker packet instead.

## Stop and return a blocker packet when

- the contract and the code disagree about a contract, a schema, or a permission
- the change needs scope the contract does not allow
- validation cannot run, or fails for a reason outside the change
- a live, irreversible, or privileged step is needed

The blocker packet has these sections: status; task ID; objective; blocker; why proceeding would be unsafe or unsupported; evidence; missing artifact, permission, decision, or contract; work completed safely before stopping; files or systems changed; current state and rollback; recommended resolution; decision needed; next action.

## Completion criteria

The change is complete when:

- every acceptance criterion passes, with the evidence shown
- protected behavior is shown unchanged
- the packet passes `template_check.py --complete`, when the handbook is present
- nothing was promoted or deployed without approval
- the packet names who reviews it next, and it is not this agent
