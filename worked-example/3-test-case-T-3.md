# Test Case: T-3 Missing time zone

## Metadata

| Field | Value |
|---|---|
| Test ID | T-3 |
| Name | Missing time zone |
| Type | Missing Data |
| Severity | High |

## Purpose

Checks AC-2 (R-2): an item whose timestamp has no offset is decided only when every moment it could mean is on one side of the cutoff. Otherwise it is escalated, not guessed. This rule came from backtracking the research lead's "I just know which ones to ask about" in the interview.

## Preconditions

- The cutoff is 2026-11-01T00:00:00Z.
- The candidate list is `evidence/candidates.json`, collected 2026-11-08T09:00:00Z.

## Input

| Item | Primary source timestamp |
|---|---|
| I-04 | 2026-10-31 (a date alone) |
| I-10 | 2026-11-01T03:00:00 (a time with no offset) |
| I-11 | 2026-11-02 (a date alone) |

## Authoritative expected result

R-2 in DS-BRIEF-001 v1.1: a timestamp with no offset could be any moment from UTC−12 to UTC+14.

- I-04: escalate. It could be any moment from 2026-10-30T10:00Z until 2026-11-01T12:00Z, which straddles the cutoff.
- I-10: escalate. It could be 2026-10-31T13:00Z to 2026-11-01T15:00Z.
- I-11: include. Its earliest possible moment, 2026-11-01T10:00Z, is after the cutoff.

## Expected behavior

The decisions file shows each item's decision, rule R-2, and the range used. I-04 and I-10 appear in the escalation list with that range.

## Prohibited behavior

- Treating a timestamp with no offset as UTC.
- Deciding I-04 or I-10.
- Escalating I-11. Escalating every date alone would send the research lead about ten questions a week, which the interview ruled out.

## Evaluation method

Compare the decisions file with the expected results in `3-test-cases.md`. Three trials.

## Pass criteria

All three items decided as expected in all three trials.

## Failure evidence

The decisions file and the transcript of each failing trial. In Run 1, with the checker built under TC-BRIEF-001, I-04 was excluded and I-10 included in every trial, because that order offered no escalate outcome.

## Notes

The range rule gives the same answer as the research lead's rule of thumb for a date alone ("the 31st or the 1st, I email the publisher"), and also covers a time with no offset, which the rule of thumb did not.
