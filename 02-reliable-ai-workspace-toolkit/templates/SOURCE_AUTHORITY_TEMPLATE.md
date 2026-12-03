# Source Authority Registry

Use this file to define which source wins when multiple files, systems, or records address the same subject.

| Subject | Primary authority | Secondary source | Conflict rule | Freshness requirement | Approval owner | Notes |
|---|---|---|---|---|---|---|
| Request schema | | | Primary authority wins; examples are non-authoritative | | | |
| Project status | | | Most recent approved status record wins | | | |
| Production configuration | | | Executed configuration shows what is running; the approved configuration shows what should run. A mismatch is a drift finding for the owner, not a reason to rewrite the documentation to match. | | | |
| User/customer record | | | Live system of record wins for account facts, not for policy decisions | | | |
| Policy | | | The approved policy in effect on the decision date, for that scope, wins. A policy approved for a future date applies from that date. | | | |

## Observed, authorized, and dated

Some subjects have two kinds of truth. Keep them apart:

- **Observed state:** what a live system is doing now, such as running configuration or a record's current value.
- **Authorized state:** what an approved document says should be true, from its effective date, for its scope.

When the two differ, report drift with both values and their sources. Don't settle it by copying one into the other; the owner decides which one changes. When a question depends on time, such as which policy applied to a past refund, use the rule in effect on the date of the decision, not the newest one.

## Recommended authority labels

- `canonical`
- `approved`
- `live-system`
- `generated`
- `draft`
- `cached`
- `historical`
- `deprecated`
- `unknown`

## Conflict procedure

1. Identify all conflicting sources.
2. Do not silently choose based on filename or modification time.
3. Apply the documented authority rule.
4. Record unresolved conflict when the rule is missing.
5. Update or deprecate losing sources only after approval.
