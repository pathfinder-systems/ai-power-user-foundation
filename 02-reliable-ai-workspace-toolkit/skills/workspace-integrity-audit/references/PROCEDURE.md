# Workspace Integrity Audit: Procedure

The detail behind each step of the workspace-integrity-audit skill. Read a step's section here before
doing that step, and the mode's list before starting.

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

## Steps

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

Use deterministic tools where available to identify the following. For instruction files, run the toolkit's
linter if it is present (see the skill's "What to load, and when"), and cite its output as evidence:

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

Use the audit report template. Without it, use these sections, in order: report metadata; executive summary;
scope and limitations (included, excluded, inaccessible or unverified, tools used); workspace map; health
scorecard; findings summary; detailed findings, one per finding with its ID, category, severity, confidence,
evidence, and proposed fix; likely wrong-answer or wrong-action scenarios; retrieval test results;
prioritized remediation plan; proposed change set; suggested recurring checks; machine-readable result;
final statement.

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
