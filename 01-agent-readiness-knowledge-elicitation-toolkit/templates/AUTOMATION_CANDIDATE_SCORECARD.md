# Automation Candidate Scorecard

Apply the gates first, then score. The score ranks candidates; the gates decide how far any of them may go.

## Gates

Each gate that applies caps the stage, whatever the score.

| Condition | Highest stage until it is fixed |
|---|---|
| The outcome, trigger, or completion check is unclear | Observe |
| Required inputs are not reliably available, or source authority is not identified | Observe |
| Failures would not be noticed (no evidence, log, or check shows a wrong result) | Draft |
| An action is irreversible, commits money or legal terms, or touches production, and no tested permission boundary limits it | Recommend |
| Prohibited actions are not listed, or no one owns escalation | Recommend |

These match the minimum viable delegation standard in `GUIDE.md`, section 15.

## Factors

Score each factor from 0 to 3. Use the anchors; score 1 or 2 for anything between them.

| Factor | 0 means | 3 means | Score | Notes |
|---|---|---|---:|---|
| Frequency | a few times a year | daily or more | | |
| Time cost | minutes a month | hours a week | | |
| Rule clarity | judgment no one can state | written rules cover the usual case | | |
| Input availability | inputs are scattered or private to one person | inputs arrive in a known place and format | | |
| Source authority | no one agrees which source wins | an authority ranking exists and is used | | |
| Output clarity | "good" is a matter of taste | the output has a defined format and required contents | | |
| Verification ease | only an expert can tell if it is right | a check or quick review shows if it is right | | |
| Reversibility | a mistake cannot be undone | a mistake is undone in minutes | | |
| Failure visibility | a wrong result looks like a right one | a wrong result is flagged by a check | | |
| Workflow stability | the process changes every month | the process has been stable for a year | | |
| Permission containment | the agent would need broad access | the agent needs only narrow, scoped access | | |
| Exception coverage | exceptions are common and undocumented | exceptions are rare and documented | | |

Raw score: 0 to 36.

## Risk deductions

| Risk | Deduction |
|---|---:|
| Irreversible action | -5 |
| Financial or legal commitment | -5 |
| Production access | -4 |
| Sensitive data | -3 |
| Ambiguous recipient | -3 |
| Weak source authority | -3 |
| Failure difficult to detect | -4 |
| High exception rate | -3 |

Final score = raw score minus deductions. It ranges from -30 to 36.

## Interpretation

| Final score | Recommendation |
|---:|---|
| 28 to 36 | Strong candidate for a controlled pilot |
| 20 to 27 | Pilot after clarification |
| 12 to 19 | Draft or recommend only |
| below 12, including negative scores | Do not automate yet |

The recommendation never goes past a gate's cap.

## Example: high value, capped by a gate

Refund decisions for a support queue score 33 raw. They are frequent, rule-based, and well documented. Issuing a refund is a financial commitment (-5), so the final score is 28, a strong candidate. But no tested permission boundary limits refunds yet, so the gate caps the pilot at Recommend. The agent drafts each refund decision with its evidence, and a person issues the refund. The cap lifts only once a tested boundary exists, for example a per-refund limit enforced by the payment system.

## Recommended stage

Tick one.

- [ ] Observe
- [ ] Draft
- [ ] Recommend
- [ ] Execute with approval
- [ ] Bounded autonomy
- [ ] Expanded autonomy

Gates that applied:
