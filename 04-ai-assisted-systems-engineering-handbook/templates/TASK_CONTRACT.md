# Task Contract

| Field | Value |
|---|---|
| Task ID | |
| Lane | Explore / Build / Promote |
| Owner | |
| Risk | Low / Medium / High / Critical |

## Objective

## Allowed scope

## Out of scope / do not change

Files, systems, and operations that must not be changed or performed. For review-only work, write "no file writes".

## Allowed network

Exact hosts and operations, or none.

## Source-of-truth artifacts

| Subject | Location | Authority |
|---|---|---|
| | | |

## Known facts

## Unknowns requiring inspection

## Risks

## Approval required

Actions that need the owner's approval before they happen, or none. "None" grants nothing; it means the task needs no approvals.

## Stop conditions

When to stop and return a blocker packet.

## Failure and recovery

Retry, fallback, rollback, and who is told. Required for the promote lane and for high or critical risk.

## Validation

## Acceptance criteria

## Independent reviewer

Someone who neither wrote nor directed the work. Required for the promote lane and for high or critical risk; otherwise write n/a.

## Required return

Completion packet / review packet

A blocker packet is always allowed when the work cannot proceed safely. Prototype-only work returns a completion packet marked Prototype Only.

The JSON form is `schemas/TASK_CONTRACT_SCHEMA.json`. Converting between the two keeps every field and value when you follow four rules:

- In a table cell, write a vertical bar as `\|`.
- In any value, write a line break as `<br>`.
- Write each list entry as one `- ` line, and an empty list as `none`.
- Write `n/a` for an optional field that is absent.

Four things cannot be carried by these rules: the text `<br>` inside any value; a line break other than LF, such as the CR in CRLF or U+2028; an Objective or Independent reviewer whose whole value is "n/a"; and a value that starts or ends with a space or tab, which Markdown does not keep. Everywhere else, in the table, a list entry, or a source-of-truth cell, "n/a" is an ordinary value. A converter must refuse a record that holds any of the four, and name the field, rather than change it. Keep that record in JSON.

Never fill a missing field by guessing.
