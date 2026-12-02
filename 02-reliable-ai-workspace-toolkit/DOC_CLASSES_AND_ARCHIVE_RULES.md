# Document Classes and Archive Rules

Rules that keep a growing set of documents easy for agents to navigate.

## Document classes

| Class | Use for |
|---|---|
| active_status | the current operating line and what each workstream may do |
| operator_procedure | commands, launchers, smoke checks, runbooks, and recovery steps |
| design_spec | implementation contracts, schemas, interfaces, and architecture |
| historical_audit | completed audits, traces, research results, and dated findings kept for provenance |
| research_branch | active experiments that must not be confused with production behavior |
| reference | stable background, glossaries, schema samples, and project maps |
| agent_harness | task routing, intake, return packets, search, memory, and model routing between people and agents |

Add the class when a document is created or next edited. Do not retrofit every historical note at once.

Optional frontmatter:

```yaml
---
title: Workstream Status Map
status: under development
class: active_status
updated: YYYY-MM-DD
---
```

Mark anything still being built with `Status: under development`.

## One owner document per subject

- Update the existing owner document instead of creating a new one.
- Create a new document only for a genuinely new subsystem, reusable tool, major workflow, or topic with no reasonable owner.
- In fast research loops, add durable updates to one consolidated owner document instead of creating a document per stage.

**Why:** in one project, a single research workstream produced about 28 per-stage documents before it was consolidated. Each was accurate when written and misleading a month later.

The same applies to scripts: one tool with parameters beats a new script for every stage.

## The docs index

- Keep one index, such as `docs/README.md`, that tells agents which document to open first.
- Update it whenever a document is added, removed, renamed, or changes role.

## Same-session updates

When behavior, workflows, commands, provider assumptions, APIs, schemas, or operating procedures change, update the owner document in the same session. Every completion packet names the document that was updated, or says why none needed it.

## Archive rules

- Keep archived documents under one folder, such as `docs/_archive/<era>/`, with a short README describing what that era was.
- Never cite an archived document as current behavior.
- Never extend an archived document. If archived work becomes relevant again, start a new owner document that links to the archive as evidence.
