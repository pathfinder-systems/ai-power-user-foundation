# Source Authority Registry

Use this file to define which source wins when multiple files, systems, or records address the same subject.

| Subject | Primary authority | Secondary source | Conflict rule | Freshness requirement | Approval owner | Notes |
|---|---|---|---|---|---|---|
| Request schema | | | Primary authority wins; examples are non-authoritative | | | |
| Project status | | | Most recent approved status record wins | | | |
| Production configuration | | | Executed configuration wins; documentation must be reconciled | | | |
| User/customer record | | | Live system of record wins | | | |
| Policy | | | Approved policy with latest effective date wins | | | |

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
