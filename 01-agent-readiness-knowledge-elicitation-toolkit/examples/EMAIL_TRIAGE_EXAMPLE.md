# Example: Email Triage

## Weak request

> Manage my email.

## Bounded workflow

Review new support messages, classify urgency and topic, draft responses for routine cases, and escalate messages involving refunds, legal claims, security, or unclear account ownership.

## Source authority

Authority depends on the question:

| Question | Authority, highest first |
|---|---|
| Account facts: plan, order history, ownership | live customer record, then prior correspondence |
| What the customer is entitled to: refunds, exceptions | approved support policy in effect on the message date, then a named support lead |
| How the product works | current product documentation, then prior correspondence |

Agent inference is never an authority. Label it as inference in the draft. When the customer record and the policy seem to conflict, for example a record that shows a refund the policy does not allow, escalate instead of choosing.

## Allowed

- read message and account
- classify
- draft reply
- apply internal label

## Prohibited

- send externally
- issue refund
- change account
- delete message
- disclose sensitive data

## Completion

- message is classified
- urgency is assigned
- draft exists when allowed
- escalation packet exists when required
- evidence links are attached
- no message has been sent

## Pilot stage

Draft, with two authorized mailbox writes: a saved draft reply and an internal label on the message. These are the only writes allowed. Nothing is sent, moved, archived, or deleted. If the pilot must leave the mailbox exactly as it was, it makes no writes there at all: it puts each proposed reply and label in a report or a local file outside the mailbox.

To check a pilot run, compare every mailbox folder before and after: with the two writes, the only differences are new drafts and labels; with none, there are no differences. For a refund question, the draft should cite the approved policy, not the customer record.
