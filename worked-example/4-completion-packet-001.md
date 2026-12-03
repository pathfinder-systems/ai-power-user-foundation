# Completion Packet: TC-BRIEF-001

## Status

Complete

## Task ID and lane

TC-BRIEF-001, build. Returned 2026-11-10 by the implementer.

## Objective

Build `check_items.py`, which marks each candidate include or exclude: include an item when the publication date on its primary source is 2026-11-01 or later (R-1); use the primary source, not reporting (R-3); exclude an item with no source (R-5).

## Result

`check_items.py` marks every candidate include or exclude. On the twelve fixture items it includes six and excludes six.

## Files or components changed

- `worked-example/check_items.py` (new)

## Behavior changed

Candidates are marked by a script instead of by eye.

## Behavior intentionally unchanged

The agent's tools and permissions, and the drafting step.

## Contracts inspected

TC-BRIEF-001, and the candidate list format in `evidence/candidates.json`.

## Validation performed

Four unit tests, written from the order's examples, all pass:

- an item dated 2026-11-01 is included
- an item dated 2026-10-31 is excluded
- a reporting date is ignored when a primary source exists
- an item with no source is excluded

## Validation not performed and why

- Trials with the full agent: not part of this order.
- The suite in `3-test-cases.md`: not named in the order's validation.

## Independent evaluation

Not done yet. The orchestrator's conformance check on 2026-11-10 found that the checker does what the order says and that the evidence supports each claim. The order names the second analyst as the independent reviewer before any brief uses the checker.

## Generated artifacts

None.

## Documentation updated / why not

n/a: the checker's docstring states the rule it applies.

## Assumptions

- The date shown on the publisher's page is the publication date.
- An item with no primary source date is excluded, since it cannot be shown to be after the cutoff.

## Risks and limitations

Timestamps are compared by their date part only.

## Promotion state

Ready for review

## Checkpoint logging decision

Logged in `progress.md`: checker built, the four order tests pass, independent review pending.

## Rollback

Delete `check_items.py`; nothing uses it yet.

## Human review required

Yes: independent review by the second analyst before any brief uses the checker.

## Next action

Independent review: [4-review-packet-001.md](4-review-packet-001.md).
