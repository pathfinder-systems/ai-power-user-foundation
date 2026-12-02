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

## Inputs

Required:

- audit mode
- target scope

Optional:

- audit configuration
- previous audit report
- source-authority registry
- context registry
- known active projects
- expected automation list
- allowed secret-scan patterns
- exclusions

## Modes

### quick

Use for a fast health check.

Minimum checks:

- entry points
- routing integrity
- current project status
- obvious conflicts
- missing authoritative sources
- high-risk secret exposure

### standard

Use for routine maintenance.

Includes:

- all quick checks
- index truth
- freshness
- context placement
- duplicate instructions
- orphan detection
- archive hygiene
- artifact lineage
- automation durability
- retrieval sampling

### deep

Use before migration, production automation, or major restructuring.

Includes:

- all standard checks
- exhaustive reference graph
- content-level conflict analysis
- deterministic duplicate and link scans
- schema validation
- permission analysis
- sensitive-data review
- historical drift
- retrieval-path testing
- machine-readable output validation

### targeted

Restrict the audit to the named project, folder, agent, automation, or knowledge store.

## Procedure

### Step 0 — Establish boundaries

Record:

- audit root
- included paths
- excluded paths
- available tools
- inaccessible areas
- whether external sources may be checked
- previous report location
- current date and timezone

Do not silently expand scope.

### Step 1 — Discover entry points

Locate, where present:

- global instruction files
- project-local instruction files
- READMEs
- indexes
- manifests
- route maps
- context registries
- source-authority files
- decision logs
- status files
- schema directories
- automation definitions
- archive markers
- secret configuration references

Create a workspace map.

### Step 2 — Validate routing

For every important route:

- confirm target existence
- confirm scope
- confirm current status
- detect ambiguity
- detect duplication
- detect deprecated targets

Then reverse the check:

- identify important artifacts with no incoming route
- identify active projects with no discoverable entry point
- identify schemas or contracts buried in output folders

### Step 3 — Validate indexes and status claims

Compare declared state with observed state.

Examples:

- file or folder counts
- active project lists
- current version labels
- automation lists
- status tables
- schema inventories
- archive inventories

Treat modification timestamps as supporting evidence, not absolute truth.

### Step 4 — Map source authority

For each major subject, identify candidate sources.

Classify each as:

- canonical
- approved
- generated
- working draft
- cached
- historical
- deprecated
- unknown

Flag unresolved conflicts.

### Step 5 — Assess freshness

Identify time-sensitive sources.

Record:

- claimed cadence
- last observed update
- evidence of successful refresh
- stale threshold
- downstream assumptions
- failure visibility

Flag silent staleness.

### Step 6 — Detect conflict and drift

Compare instructions and claims across:

- global and local scopes
- current and archived areas
- contracts and examples
- status files and operational outputs
- automation definitions and documentation
- memory files and approved decisions

Do not collapse differences that may be intentionally scoped.

### Step 7 — Assess context placement

Classify major context as:

- durable global
- durable project-local
- situational
- operational output
- archive
- restricted

Flag material misplaced context.

### Step 8 — Assess bloat and duplication

Use deterministic tools where available to identify:

- exact duplicate files
- repeated blocks
- broken links
- unbounded logs
- redundant indexes

Use semantic review for near-duplicate instructions and summaries.

### Step 9 — Check lineage

Sample high-impact outputs.

Confirm they identify enough of:

- source inputs
- date
- version or commit
- tool or process
- configuration
- approval state
- supersession status

### Step 10 — Check automation durability

For each automation in scope, assess:

- purpose
- schedule
- inputs
- outputs
- owner
- last success
- error reporting
- deduplication
- freshness dependency
- retirement rule

### Step 11 — Check security boundaries

Search safely for likely secret or sensitive-data exposure.

Never print secret values.

Record:

- location
- category
- risk
- recommended secure storage
- whether history rewrite may be required

### Step 12 — Run retrieval samples

Choose representative questions based on the workspace.

For each:

- expected source
- documented route
- actual route
- distractions
- result
- failure cause

### Step 13 — Produce report

Use the audit report template.

Every finding must include evidence and confidence.

### Step 14 — Produce proposed change set

Group proposed changes by:

- low risk
- medium risk
- high risk
- critical

Do not execute them.

## Finding categories

- routing
- index
- authority
- freshness
- conflict
- placement
- bloat
- duplication
- lineage
- automation
- security
- permission
- archive
- retrieval
- documentation

## Severity

- critical
- high
- medium
- low
- info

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
