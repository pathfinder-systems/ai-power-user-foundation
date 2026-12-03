# Sample AI Workspace Integrity Audit

## Executive summary

The workspace is usable but has three material reliability risks:

1. two files claim to define the current request schema
2. the project index points to a renamed folder
3. a scheduled knowledge refresh has not produced a new artifact in 19 days

No files were changed.

## Health scorecard

| Category | Status | Key observation |
|---|---|---|
| Routing | Red | One canonical project route is broken |
| Index truth | Yellow | Two new projects are not indexed |
| Source authority | Red | Schema authority is unresolved |
| Freshness | Red | Meeting-data refresh appears stale |
| Conflict control | Yellow | Archived instructions lack replacement links |
| Security | Green | No exposed secret values found in sampled scope |

## Findings summary

| ID | Category | Severity | Confidence | Summary |
|---|---|---|---|---|
| F-001 | Authority | High | High | Two request schemas are both described as current |
| F-002 | Routing | High | High | Project index points to nonexistent folder |
| F-003 | Freshness | Medium | Medium | Scheduled meeting ingestion appears stale |
| F-004 | Archive | Low | High | Deprecated guide has no replacement pointer |

## F-001 — Conflicting request schemas

- **Evidence:** `contracts/request.schema.json` and `docs/request-schema.md` define different required fields.
- **Likely consequence:** agents may generate payloads that pass documentation review but fail runtime validation.
- **Recommended fix:** designate the executable JSON Schema as canonical; label the Markdown file explanatory; reconcile examples.
- **Deterministic validation:** validate all examples against the canonical schema.
- **Approval required:** yes.

## F-002 — Broken project route

- **Evidence:** `PROJECTS.md` points to `projects/alpha-v1/`; the observed folder is `projects/alpha/`.
- **Likely consequence:** agents may report that the project is missing or search broadly.
- **Recommended fix:** update the route after confirming the rename was intentional.
- **Approval required:** yes.

## F-003 — Stale meeting ingestion

- **Evidence:** automation registry says weekly; newest output is 19 days old. No accessible execution log was found.
- **Likely consequence:** summaries may omit recent decisions while appearing complete.
- **Recommended fix:** inspect job history, expose last-success metadata, and alert on missed cadence.
- **Approval required:** yes.

## F-004 — Deprecated guide without a replacement

- **Evidence:** `docs/archive/setup-guide-v1.md` is marked deprecated but names no replacement; `docs/setup.md` covers the same steps.
- **Likely consequence:** an agent that finds the old guide by search may follow outdated steps.
- **Recommended fix:** add a line at the top of the archived guide that names `docs/setup.md` as its replacement.
- **Deterministic validation:** every file marked deprecated names a replacement that exists.
- **Approval required:** yes.

## Proposed change set

| Change ID | Finding | Action | Risk | Approval |
|---|---|---|---|---|
| C-001 | F-001 | Declare canonical request schema | Medium | Pending |
| C-002 | F-002 | Repair project route | Low | Pending |
| C-003 | F-003 | Add automation freshness alert | Medium | Pending |
| C-004 | F-004 | Add replacement link to deprecated guide | Low | Pending |

No changes were made during this audit.

## Machine-readable result

The same audit as JSON, valid against `schemas/AUDIT_RESULT_SCHEMA.json`, is `schemas/examples/sample_audit.valid.json`.
