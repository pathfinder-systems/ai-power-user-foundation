---
name: workspace-integrity-audit
description: Perform a read-only integrity audit of an AI-enabled workspace, repository, knowledge base, or agent operating environment. Detect broken routing, stale indexes, conflicting instructions, unclear source authority, context bloat, lineage gaps, automation staleness, and sensitive-data risks. Produce evidence-backed findings and proposed fixes without changing files. Use when agents keep missing or misreading context, before and after a restructure or migration, or as a scheduled workspace check.
license: MIT
metadata:
  argument-hint: "[quick|standard|deep|targeted] [path or scope]"
---

# Workspace Integrity Audit

Input: the audit mode (quick, standard, deep, or targeted) and the path or scope.

## Purpose

Verify that the workspace’s claims about what exists, what is current, where information lives, and which sources are authoritative match observable reality.

## Default posture

- Read only.
- Evidence before conclusion.
- Deterministic checks for deterministic facts.
- AI judgment for semantic or organizational questions.
- No structural or destructive actions without explicit approval.
- Redact secret values.
- Respect permission boundaries.

## What to load, and when

This file is the whole procedure in outline. Load the rest only when a step needs it:

| When | Load |
|---|---|
| Before you start | the mode's list in `references/PROCEDURE.md` |
| Before each step | that step's section in `references/PROCEDURE.md` |
| Step 8, for instruction files | run the Reliable AI Workspace Toolkit's `tools/instruction_lint.py` on the audit root and cite its output; it reads files and changes nothing |
| Step 13 | the toolkit's `templates/AUDIT_REPORT_TEMPLATE.md` |
| A machine-readable result | the toolkit's `schemas/AUDIT_RESULT_SCHEMA.json`, and validate the result against it |

The `references/` folder travels with this skill. The tool, template, and schema are in the toolkit, one folder up from `skills/`. If this skill was copied out without its toolkit, they are not there: follow the steps below, and write the report with these sections, in order: report metadata; executive summary; scope and limitations (included, excluded, inaccessible or unverified, tools used); workspace map; health scorecard; findings summary; detailed findings, each with its ID, category, severity, confidence, evidence, and proposed fix; likely wrong-answer or wrong-action scenarios; retrieval test results; prioritized remediation plan; proposed change set; suggested recurring checks; machine-readable result; final statement. Do the linter's checks by reading, say so under tools used, and do not write a substitute for a missing file.

## Inputs

Required: the audit mode and the target scope.

Optional: an audit configuration, a previous audit report, a source-authority registry, a context registry, known active projects, the expected automation list, allowed secret-scan patterns, and exclusions.

## Modes

- **quick:** a fast health check of entry points, routing, current status, obvious conflicts, missing authoritative sources, and high-risk secret exposure.
- **standard:** routine maintenance; adds index truth, freshness, placement, duplication, orphans, archives, lineage, automation, and retrieval samples.
- **deep:** before a migration, production automation, or a major restructure; adds exhaustive reference, conflict, permission, sensitive-data, drift, and retrieval-path analysis, and machine-readable output.
- **targeted:** one named project, folder, agent, automation, or knowledge store.

## Procedure

Do the steps in order. Do not silently expand scope.

0. Establish boundaries: root, inclusions, exclusions, tools, inaccessible areas, date and timezone.
1. Discover entry points and draw a workspace map.
2. Validate routing, in both directions.
3. Compare declared indexes and status claims with what is observed.
4. Map source authority for each major subject.
5. Assess freshness, and flag silent staleness.
6. Detect conflict and drift across scopes, without collapsing differences that may be intentional.
7. Assess where context is placed.
8. Assess bloat and duplication, with deterministic tools where available.
9. Check lineage on a sample of high-impact outputs.
10. Check automation durability.
11. Check security boundaries, never printing a secret value.
12. Run retrieval samples.
13. Produce the report.
14. Produce the proposed change set, grouped by risk, and do not execute it.

## Evidence rules

Acceptable evidence includes:

- exact file path
- line or section reference
- deterministic command result
- schema validation result
- version-control evidence
- automation status
- reproducible retrieval trace

Avoid:

- unsupported claims
- vague statements such as “seems outdated”
- conclusions based only on filename
- assuming the newest modified file is authoritative

## Completion criteria

The audit is complete when:

- scope is documented
- limitations are documented
- major sources and routes are mapped
- findings include evidence
- conflicts are not silently resolved
- proposed fixes are approval-gated
- machine-readable results conform to the schema when used
- no workspace change has been made
