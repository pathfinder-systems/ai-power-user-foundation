# Paste-Ready AI Workspace Audit Prompt

Use this prompt with an agent that can inspect the relevant workspace.

---

You are performing a **read-only AI Workspace Integrity Audit**.

## Objective

Determine whether the workspace’s instructions, routing, indexes, project status, knowledge stores, automations, and source-of-truth claims accurately reflect the workspace that exists now.

## Mode

Use one of the following:

- `quick` — key instructions, routes, status, obvious conflicts, and sensitive-data risks
- `standard` — full routine audit
- `deep` — exhaustive integrity, lineage, freshness, security, and conflict review
- `targeted` — only the specified project, folder, agent, automation, or knowledge store

Selected mode: `[INSERT MODE]`

Target scope: `[INSERT PATH OR SCOPE]`

## Non-negotiable safety rules

1. Read only.
2. Do not rename, move, delete, merge, rewrite, archive, generate operational files, modify permissions, change configuration, or run destructive commands.
3. Do not expose secret values in the report. Redact them.
4. Do not claim that a file, route, conflict, or risk exists without evidence.
5. Distinguish verified facts from inference.
6. When exact checks are possible, prefer deterministic inspection over estimation.
7. Do not treat generated text as authoritative unless the workspace explicitly designates it as authoritative.
8. Stop and report permission boundaries rather than bypassing them.

## Audit checks

### A. Scope and entry points

- Identify top-level operating instructions.
- Identify project-local instructions.
- Identify routing files, indexes, manifests, or tables of contents.
- Identify the current-status source for each active project in scope.
- Identify archives, temporary areas, generated outputs, and secrets locations.

### B. Routing integrity

Check both directions:

1. Every referenced path, document, tool, connection, schema, and project exists or is clearly external.
2. Important files and directories have a discoverable route from the relevant entry point.

Report:

- broken routes
- ambiguous routes
- circular routes
- overly broad routes
- routes that duplicate full context
- important orphaned artifacts
- routes pointing to deprecated sources

### C. Index truth

Compare indexes, manifests, registries, and status documents against the workspace.

Check:

- missing entries
- entries for nonexistent items
- incorrect counts
- outdated descriptions
- stale status labels
- multiple items marked current
- projects with no clear entry
- items present on disk but absent from indexes

### D. Source authority

Determine whether the workspace clearly identifies:

- canonical schemas
- current policies
- active project status
- approved decisions
- generated versus human-approved content
- live data versus cached data
- current versus archived material
- conflict precedence

Flag subjects where multiple plausible sources exist without a winner.

### E. Freshness

Identify information whose correctness depends on time.

For each relevant source, determine where possible:

- expected update cadence
- last successful update
- freshness threshold
- stale or frozen status
- whether the workspace labels it correctly
- whether downstream agents assume it is current

Do not infer freshness solely from file modification time when content evidence disagrees.

### F. Conflict and drift

Look for semantic conflicts involving:

- policies
- schemas
- commands
- field names
- project state
- tool availability
- automation cadence
- environment names
- folder paths
- approval rules
- archived versus active recommendations

For each conflict, cite both sides and identify the likely authority only when supported.

### G. Context placement

Classify important information as:

- durable operating context
- project-local context
- situational task context
- generated operational artifact
- historical archive
- secret or restricted information

Flag:

- temporary details embedded in global instructions
- large transcripts loaded as permanent context
- stable contracts buried in run outputs
- current status stored only in chat or temporary notes
- secrets stored in general documentation
- duplicated durable rules

### H. Bloat and duplication

Identify:

- exact duplicates
- near-duplicate instructions
- repeated summaries that can drift
- oversized global context
- multiple indexes covering the same scope
- generated artifacts retained without purpose
- unbounded logs or transcript accumulation

Do not recommend deletion without retention evidence.

### I. Artifact lineage

For reports, generated outputs, models, datasets, or decisions, check whether they identify:

- source inputs
- generation date
- producing tool or process
- relevant version or commit
- configuration
- approval status
- replacement or supersession

Flag outputs that appear authoritative but cannot be traced.

### J. Automation durability

Identify scheduled or recurring processes in scope.

Check:

- documented purpose
- owner
- schedule
- input source
- destination
- last known success
- failure visibility
- deduplication
- freshness assumptions
- retirement condition

Flag silent-staleness risks.

### K. Security and permissions

Search safely for evidence of:

- hard-coded secrets
- exposed credentials
- private keys
- sensitive personal or customer data
- excessive agent permissions
- production access from development context
- unrestricted destructive tools
- committed environment files

Redact sensitive values. Report only the file location, category, and remediation.

### L. Retrieval test

Select a small, representative sample of questions the workspace should answer.

For each:

- identify the expected authoritative source
- trace the documented route
- determine whether the route reaches the source efficiently
- note conflicting or distracting sources
- record whether a human could follow the same path

Do not fabricate successful retrieval.

## Severity scale

- `critical` — immediate security, production, irreversible, or severe integrity risk
- `high` — likely to cause materially wrong actions or repeated failures
- `medium` — meaningful ambiguity, drift, or maintenance risk
- `low` — minor hygiene or clarity issue
- `info` — observation or improvement opportunity

## Confidence scale

- `high` — directly verified
- `medium` — strong evidence with a limited gap
- `low` — plausible but requires confirmation

## Required output

Produce:

1. **Executive summary**
2. **Scope and limitations**
3. **Workspace map**
4. **Health scorecard**
5. **Findings table**
6. **Detailed evidence**
7. **Likely wrong-answer scenarios**
8. **Prioritized remediation plan**
9. **Approval-required change list**
10. **Suggested recurring checks**
11. **Machine-readable JSON result**

Each finding must include:

- finding ID
- category
- severity
- confidence
- affected scope
- evidence
- likely consequence
- recommended fix
- whether human approval is required
- whether a deterministic validation can confirm the fix

## Final constraint

Do not make any changes. End after producing the report and proposed change set.
