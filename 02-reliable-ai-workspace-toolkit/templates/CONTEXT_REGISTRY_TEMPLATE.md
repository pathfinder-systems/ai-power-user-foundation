# Context Registry

Use this registry to identify what context exists, why it exists, where it belongs, and how it should be maintained.

| Context ID | Name | Scope | Type | Location | Authority | Owner | Freshness | Review date | Retention | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| CTX-001 | | Global / Project / Task | Durable / Situational / Operational / Archive / Restricted | | Canonical / Approved / Draft / Generated / Historical | | | | | |

## Type definitions

- **Durable:** stable information used across tasks
- **Situational:** task-specific or time-specific information
- **Operational:** generated run output, report, log, or artifact
- **Archive:** historical information retained for reference
- **Restricted:** secrets or sensitive information requiring limited access

## Registry rules

1. Durable context must have an owner.
2. Time-sensitive context must define freshness.
3. Generated context must not become authoritative without approval.
4. Historical context must be visibly marked.
5. Restricted context must not expose secret values.
6. Temporary context should have a retention or review rule.
