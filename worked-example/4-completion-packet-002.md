# Completion Packet: TC-BRIEF-002

## Status

Complete

## Task ID and lane

TC-BRIEF-002, build. Returned 2026-11-13 by the implementer.

## Objective

Rebuild `check_items.py` so that it applies R-1, R-2, R-3, and R-5 exactly as DS-BRIEF-001 states them, and marks each candidate include, exclude, or escalate with the rule that decided it.

## Result

`check_items.py` decides every candidate and gives the rule and the UTC moment or range it used. On the twelve fixture items: four include, five exclude, three escalate, matching `3-test-cases.md`.

## Files or components changed

- `worked-example/check_items.py` (rewritten)

## Behavior changed

- Compares moments in UTC, using the publisher's offset; exactly at the cutoff is not after it (R-1).
- A timestamp with no offset is treated as any moment from UTC−12 to UTC+14, and escalated when that range straddles the cutoff (R-2).
- An item with no primary source is escalated (R-3).
- Every decision names its rule.

## Behavior intentionally unchanged

- R-5: an item with no source is still excluded and listed as unsupported.
- The candidate list format.
- The agent's tools, which are outside this order.

## Contracts inspected

DS-BRIEF-001: R-1, R-2, R-3, and R-5, compared line by line with the quotes in the order; they match. ES-BRIEF-001: AC-1, AC-2, AC-3, and AC-5.

## Validation performed

- `python check_items.py evidence/candidates.json --json`: each decision equals the expected result in `3-test-cases.md`, for all twelve items.
- `python verify.py`: the checker, trace, and quotes checks pass. The trials, safety, and history checks wait for Run 2 and the promotion review, which come after this packet.
- The four tests written from TC-BRIEF-001 were replaced by the suite. One of them asserted that an item dated 2026-11-01 with no time is included; R-2 says to escalate it.

## Validation not performed and why

Trials with the full agent: the second analyst runs them as the independent reviewer (Run 2).

## Independent evaluation

Requested from the second analyst: Run 2 of the suite, three trials per task. The result is recorded in `evidence/trials.json` and the promotion review.

## Generated artifacts

None. The decisions file is produced at run time.

## Documentation updated / why not

The checker's docstring quotes R-1, R-2, R-3, and R-5 from DS-BRIEF-001.

## Assumptions

Offsets in timestamps are correct as the publisher gives them.

## Risks and limitations

R-2 escalates every date alone that falls on the cutoff date or the day before. In a normal week that should be a few items; the outcome metrics in ES-BRIEF-001 count escalations so the research lead can see if it is more.

## Promotion state

Ready for review

## Checkpoint logging decision

Logged in `progress.md`: checker rebuilt, the suite's expected results match, Run 2 requested.

## Rollback

The TC-BRIEF-001 checker fails the suite, so it is not a rollback target. To roll back, withdraw the checker and return the workflow to Draft.

## Human review required

Yes: Run 2, then the promotion review.

## Next action

Run 2 and [4-promotion-review.md](4-promotion-review.md).
