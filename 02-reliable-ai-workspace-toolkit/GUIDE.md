# Building a Reliable AI Workspace

## 1. What an AI workspace is

An AI workspace is the collection of files, instructions, indexes, tools, memories, project artifacts, and data connections an AI system uses to understand and perform work.

It may include:

- system or agent instructions
- project documentation
- schemas and contracts
- task files
- research notes
- generated reports
- scripts and automations
- meeting or transcript archives
- indexes and routing tables
- external data connections
- logs, decisions, and status documents

The main challenge is not storing information. It is ensuring the right information is found, trusted, and used at the right time.

---

## 2. Four common context failures

### 2.1 Incorrect context

A false, outdated, or unverified statement is treated as true.

Examples:

- an old API path remains in a setup guide
- a stale project status says a system is live
- a copied document contains an invalid assumption
- an agent memory preserves a conclusion that was later disproven

**Control:** verify important claims against authoritative evidence.

### 2.2 Context overload

Too much material is loaded or searched for a task.

Effects:

- slower retrieval
- higher token and compute cost
- irrelevant details leaking into answers
- reduced attention to the most important instructions
- difficulty distinguishing active work from historical material

**Control:** route to the smallest useful context set.

### 2.3 Missing or poorly routed context

The correct information exists but cannot be found, is not indexed, or is stored where the agent does not expect it.

Examples:

- an important file is orphaned
- a route points to the wrong folder
- a project lacks a local README or index
- a tool is available but not documented
- a current status file is missing

**Control:** test routes in both directions: referenced paths must exist, and important files must be discoverable.

### 2.4 Conflicting context

Two or more sources disagree, and the agent does not know which one wins.

Examples:

- old and new policies coexist
- multiple schema examples use different fields
- two project plans claim to be current
- local instructions conflict with global instructions
- archived reports are not marked as historical

**Control:** define source authority, effective dates, deprecation status, and conflict rules.

---

## 3. Durable context versus situational context

### Durable context

Information that should remain useful across many tasks.

Examples:

- stable policies
- architecture
- schemas
- naming conventions
- safety boundaries
- team roles
- recurring workflows
- source-of-truth rules
- project-level operating instructions

Durable context should be concise, maintained, and clearly authoritative.

### Situational context

Information required for a particular task, moment, or run.

Examples:

- the current ticket
- today’s market data
- a temporary debugging trace
- a recent meeting transcript
- a one-time customer request
- a candidate output awaiting review
- the current cutoff date for a search

Situational context should be loaded just in time and should not automatically become durable memory.

### Practical test

Ask:

> Will this still be useful and true for many future tasks?

- **Yes:** consider durable context.
- **No:** keep it task-specific, dated, or archived.
- **Uncertain:** store it as provisional and assign a review date.

---

## 4. A practical workspace model

A reliable workspace usually needs six layers.

### Layer 1 — Global operating rules

Contains:

- safety requirements
- general coding or research rules
- tool-use rules
- naming conventions
- approval boundaries

Keep this small. It should not contain every project detail.

### Layer 2 — Routing

Contains:

- where project information lives
- where schemas live
- where current status lives
- where historical artifacts live
- where secrets are expected to live
- which tools or connections are available

A router should point. It should not duplicate full documents.

### Layer 3 — Project-local context

Each project should define:

- purpose
- active status
- current scope
- source-of-truth files
- local commands or workflows
- known constraints
- deprecated areas
- ownership

### Layer 4 — Knowledge stores

Segment distinct knowledge that grows independently.

Examples:

- meeting transcripts
- customer records
- product research
- engineering decisions
- media transcripts
- market research

Segment by retrieval need, not merely by file type.

### Layer 5 — Operational artifacts

Contains:

- tasks
- run outputs
- reports
- test results
- logs
- temporary exports
- review packets

These artifacts should be dated and linked to their source inputs.

### Layer 6 — Archive

Historical information remains accessible but cannot silently appear current.

Archive entries should include:

- status: archived or deprecated
- effective period
- replacement source
- reason for retirement
- retention policy

---

## 5. Source authority

Every workspace should answer:

1. Which file is authoritative for this subject?
2. What happens when two sources conflict?
3. How is the current version identified?
4. How are older versions marked?
5. Which information requires external verification?
6. Which data is generated and which is manually approved?

A simple precedence model:

1. executed system state or verified live data
2. locked contracts and approved schemas
3. current project status and decision records
4. maintained project documentation
5. working notes and draft outputs
6. historical or archived material
7. inferred or generated content

This order will vary by project. Document the actual order rather than assuming one.

---

## 6. Routing rules

Good routing rules are:

- explicit
- path-specific
- easy to test
- non-duplicative
- scoped
- maintained with the files they reference

Weak rule:

> Look in the documentation when needed.

Strong rule:

> For the current request schema, read `contracts/request.schema.json`. Do not infer fields from examples.

A route should include:

- trigger: when to use it
- target: exact location or retrieval method
- authority: whether it is canonical
- fallback: what to do when missing
- freshness rule: when verification is required

### Exact search before ranked search

Use exact search first when the target is a known string: a filename, route, configuration key, schema field, heading, artifact path, or quoted error. Exact search gives line-level evidence and confirms whether a contract phrase exists.

Use ranked or semantic search when the target is a concept or the wording may differ between documents. Treat those results as hints for finding the owner document, then confirm with exact search or by reading the document.

---

## 7. Auditing the workspace

### Quick audit

Use when:

- the workspace is small
- you need a fast health check
- a recent change may have broken routing

Checks:

- top-level instructions
- key routes
- missing files
- obvious conflicts
- current status
- secrets exposure

### Standard audit

Use for regular maintenance.

Adds:

- index accuracy
- stale content
- duplicate instructions
- orphaned important files
- authority mapping
- archive hygiene
- automation freshness
- context placement

### Deep audit

Use before migrations, major automation, or production use.

Adds:

- full reference graph
- content-level conflicts
- lineage verification
- machine-readable schema checks
- sensitive-data review
- permission boundaries
- historical drift
- deterministic repository scans
- sampling of retrieval behavior

### Targeted audit

Use for one folder, project, agent, automation, or knowledge base.

---

## 8. Deterministic checks versus AI review

Use code or system tools for facts that can be measured exactly:

- whether a path exists
- file counts
- hashes
- duplicate files
- broken links
- schema validation
- timestamps
- dependency versions
- secret patterns
- test status
- scheduled-job status

Use AI judgment for:

- whether two instructions conflict semantically
- whether information is placed in the wrong layer
- whether a routing rule is understandable
- whether a document appears stale
- whether a proposed structure reduces ambiguity
- whether a source-authority policy is incomplete

The strongest audit combines both.

---

## 9. Retrieval failure backtracking

When an agent fails to find known information, do not stop at the corrected answer.

Capture:

1. what it searched
2. which routes it followed
3. which source it selected
4. where the correct information actually lived
5. why the correct source was missed
6. whether the failure was caused by naming, routing, indexing, permissions, scope, or stale instructions
7. the smallest durable fix

Prefer fixing the route or source metadata over adding more generic instructions.

---

## 10. Automation and freshness

Automate updates only when the information is:

- consistently available
- useful on a recurring basis
- safe to ingest
- structured enough to validate
- assigned a clear destination
- governed by retention and deduplication rules

Every automated feed should define:

- source
- cadence
- last successful update
- failure behavior
- deduplication key
- destination
- owner
- freshness threshold
- retirement condition

A stale automation is worse than no automation when the workspace assumes it is current.

---

## 11. Security boundaries

Do not place secrets directly in general context files.

Prefer:

- environment variables
- secret managers
- restricted configuration stores
- documented secret names without secret values

Audit for:

- API keys
- tokens
- passwords
- private keys
- customer data
- personal data
- internal URLs
- production credentials
- accidentally committed `.env` files

An AI agent should receive only the access required for the current task.

Instruction files, hooks, and memory steer agents that act with your permissions, so they are part of the attack surface. See `INSTRUCTION_FILES.md`, the upkeep rules in `SESSION_MEMORY_PROTOCOL.md`, and Toolkit 04's `AGENT_THREAT_MODEL.md`.

---

## 12. Approval model

The default audit should be read-only.

Changes should be grouped by risk:

| Risk | Examples | Approval |
|---|---|---|
| Low | add missing index entry, fix broken link | explicit approval |
| Medium | move files, merge instructions, archive stale docs | explicit review |
| High | delete files, alter schemas, change automation, modify permissions | individual approval plus backup |
| Critical | production changes, secrets, irreversible actions | separate controlled procedure |

Never treat “clean up everything” as sufficient authorization for destructive changes.

---

## 13. Maintenance cadence

### Weekly

- review failed automations
- confirm active project status
- inspect new orphaned artifacts
- check high-value data freshness

### Monthly

- run a standard audit
- review duplicate instructions
- update source authority
- archive completed temporary work
- inspect secrets and permissions
- lint instruction files (`tools/instruction_lint.py`)
- review a memory consolidation proposal

### Quarterly

- run a deep audit
- test retrieval paths
- review folder boundaries
- retire unused automations
- validate disaster recovery and backups

### After major changes

- audit before migration
- record expected changes
- audit after migration
- compare results
- preserve rollback artifacts

---

## 14. Signs the workspace needs restructuring

- agents repeatedly ask where files live
- the same fact is maintained in several places
- old decisions regularly reappear
- search takes longer as the workspace grows
- project status is unclear
- important files are found only through broad search
- agents use examples instead of contracts
- automations silently stop updating
- users cannot navigate the workspace manually
- archived information looks current
- nobody knows which source wins

---

## 15. Minimum viable standard

A workspace is in reasonable condition when:

- each active project has a clear local entry point
- authoritative sources are named
- routing paths are valid
- current and historical information are distinguishable
- temporary outputs are not treated as durable policy
- important automated feeds expose freshness
- sensitive information is separated
- audits are read-only by default
- proposed changes include evidence
- retrieval failures lead to root-cause repair
