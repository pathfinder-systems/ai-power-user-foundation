# Reliable AI Workspace Toolkit — Complete Edition

> Platform-neutral guide, audit prompt, reusable skill, templates, examples, schema, and maintenance checklist.

> Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

> Single-file reading edition of version 1.1, generated from the toolkit's files. It holds every guide, prompt, template, checklist, example, and schema. The instruction-file linter (`tools/instruction_lint.py`), the optional audit configuration example (`templates/AUDIT_CONFIG_EXAMPLE.yaml`), and the schema's examples (`schemas/examples/`) are separate files. Get them from the repository or the toolkit ZIP. The license is at the end.

---

# Overview

A platform-neutral toolkit for building and maintaining AI workspaces that stay accurate as files, projects, agents, automations, and knowledge bases grow.

It works with local folders, Git repositories, cloud-synced workspaces, coding agents, research agents, and general-purpose AI assistants.

Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

## What is included

- `GUIDE.md` — principles and operating model
- `SESSION_MEMORY_PROTOCOL.md` — file-based memory for agents across sessions
- `DOC_CLASSES_AND_ARCHIVE_RULES.md` — document classes, owner documents, and archive rules
- `INSTRUCTION_FILES.md` — one canonical `AGENTS.md`, pointer files, nested files, size, and linting
- `tools/instruction_lint.py` — deterministic checks for instruction files
- `AI_WORKSPACE_AUDIT_PROMPT.md` — paste-ready read-only audit prompt
- `skills/workspace-integrity-audit/SKILL.md` — reusable audit skill, which loads its step-by-step procedure from `references/PROCEDURE.md` only when a step needs it
- `templates/AUDIT_REPORT_TEMPLATE.md` — structured audit report
- `templates/CONTEXT_REGISTRY_TEMPLATE.md` — durable context inventory
- `templates/SOURCE_AUTHORITY_TEMPLATE.md` — source-of-truth hierarchy
- `templates/WORKSTREAM_STATUS_MAP_TEMPLATE.md` — what each workstream may do right now
- `templates/STEP_CONTEXT_TEMPLATE.md` — the contract for one step of a staged pipeline: what to read, do, write, and check
- `templates/AUDIT_CONFIG_EXAMPLE.yaml` — optional audit configuration
- `examples/SAMPLE_FOLDER_STRUCTURE.md` — example architecture, including a staged pipeline of numbered step folders
- `examples/SAMPLE_AUDIT_REPORT.md` — example findings
- `schemas/AUDIT_RESULT_SCHEMA.json` — machine-readable result schema
- `schemas/examples/` — the sample audit as valid JSON, and an invalid result for comparison
- `CHECKLIST.md` — quick maintenance checklist
- `DISCORD_POST.md` — paste-ready community announcement
- `LICENSE.md` — MIT License

## Core rule

Indexes, routing files, memory documents, and project-status files are claims about reality. Periodically verify those claims against the actual workspace.

## Safety posture

The audit is read-only by default.

It may identify problems and propose changes, but it must not rename, move, delete, merge, rewrite, archive, or create operational files without explicit approval.

## Quick start

1. Copy `AI_WORKSPACE_AUDIT_PROMPT.md`.
2. Give it to an agent that can inspect your workspace.
3. Select `quick`, `standard`, `deep`, or `targeted` mode.
4. Review the evidence and proposed fixes.
5. Approve changes individually or as a clearly defined batch.

## Recommended cadence

| Workspace type | Suggested cadence |
|---|---:|
| Small personal workspace | Monthly |
| Active multi-project workspace | Every 1–2 weeks |
| Automated or production workspace | Weekly plus event-driven checks |
| Major restructure or migration | Before and after |

## Design principles

1. Separate durable knowledge from task-specific context.
2. Keep authoritative sources identifiable.
3. Route before loading.
4. Prefer evidence over confidence.
5. Use deterministic checks for deterministic facts.
6. Preserve history without letting history impersonate the present.
7. Repair retrieval failures at their cause.
8. Require approval before destructive or structural changes.

## Worked example

The Foundation repository's [worked example](https://github.com/pathfinder-systems/ai-power-user-foundation/tree/v1.1/worked-example) follows one rule through all four toolkits. This toolkit covers step 3: the source authority registry (`2-source-authority.md`), which settles that the delegation spec outranks any order and that a publisher's timestamp outranks reporting. The independent review later applies that rule to catch a wrong order. The next handoff is Toolkit 03's execution spec. The example is in the repository only, not in the ZIP files or the complete editions; the link opens it as released with version 1.1.

## Use at your own risk

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [License](#license), at the end of this file.

---

# Guide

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

---

# Session Memory Protocol

A lightweight, file-based memory for agents that work in the same workspace across many sessions.

Keep the memory folder out of version control: it is local operator state. Anything another agent must rely on has to reach the repository or the task order itself.

## Files

| File | Holds | Write style |
|---|---|---|
| `identity.md` | shared identity, role, and startup contract | edit when a role changes |
| `user.md` | compact, durable collaboration preferences | edit on a confirmed change |
| `memory.md` | the top three current context points | replace points as the goal, blocker, or next action changes |
| `current_handoff.md` | next task, first reads, immediate guardrails, working-tree cautions | see *Handoff card* below |
| `ledger.md` | dated decisions, file ownership history, cross-session handoff notes | append only; with concurrent sessions, one writer at a time (see *Concurrent sessions*) |
| `task_history/` | archived task orders | add one per meaningful order |
| `task_history/index.jsonl` | one row per archived order: goal, stage, branch, remote, working-tree state | append only |
| `docs_index.jsonl` | curated pointers to documents future sessions should open | review monthly; remove stale pointers |
| `search/` | generated retrieval index | rebuild; replace atomically |
| `sessions/` | optional heartbeat files when several sessions run at once | one per session |
| `claims/` | one claim file per claimed workstream or path, when several sessions run at once | create only if absent; replace only on takeover |

An example folder name is `.agent-session/`. Use whatever your tools expect.

## Startup

1. Read the repository guardrails (`AGENTS.md` or equivalent).
2. Read `identity.md`, `user.md`, `memory.md`, and `current_handoff.md`.
3. Read `ledger.md` only when deeper context, handoff state, or file ownership matters.

## Context budget

- Never carry full chat transcripts forward.
- Startup context is the top three points in `memory.md` plus the handoff card.
- Search before loading: use the task index, the docs index, and the search tool to find the smallest relevant document.

## Handoff card

`current_handoff.md` is a router, not a history file. It points to current owner documents and holds only the next task, immediate guardrails, and working-tree cautions.

Choose one write style and state it at the top of the file:

- **Single owner:** overwrite the card when the next task changes. Move durable decisions to the ledger and detailed history to owner documents.
- **Shared by several agents or workstreams:** give each workstream its own current file, such as `handoff/<workstream>.md`, and make `current_handoff.md` a short list of links to them. Only that workstream rewrites its own file, and before it does, it appends the old entry to the ledger. History is kept in full, and what every session reads at startup stays short. Separate files matter: when two sessions each read one shared file, change their own entry, and save the whole file, the second save silently discards the first. If one shared file cannot be avoided, save it only if it is unchanged since you read it, with a conditional write the storage enforces or under a lock; otherwise read it again and reapply your one entry.

Different documents describing different write styles for the same file is a common contradiction. Pick one per file and write it down.

## Concurrent sessions

When more than one session may edit the workspace:

- each session writes or updates a heartbeat file under `sessions/`;
- ownership of files is decided by claims (below) and recorded in the ledger;
- a session leaves files in another session's active workstream alone.

Ownership rules hold only where the storage enforces them. A check followed by a write always leaves a gap, because another session can act between the two. Two gaps matter:

- **Two claims at once.** Two sessions check, both find the files free, and both claim them. Plain appends to one shared ledger can also lose a record when two land at the same moment: in one test on an ordinary local file system, two simultaneous appends kept only one record in most runs.
- **A takeover during a write.** A paused session confirms its claim, another session takes the files over and saves, and the paused session then saves over that work. Re-reading the claim just before saving does not close this gap; the takeover can land between the read and the save.

Rules:

1. **Claim with an operation only one session can win.** Create one claim file per workstream or path, such as `claims/<workstream>.claim`, with a create that fails when the file already exists. Most file systems and object stores offer one: an exclusive create, or a put that succeeds only if the object is absent. The session whose create succeeds owns the files. The claim records its claim ID, session, files, time, and a generation number, starting at 1. Then append the claim to the ledger as history. Do not decide ownership from a shared ledger unless every append to it is atomic.
2. **Bind every write to the claim's generation.** A write to a claimed file must succeed only if the claim still holds the writer's generation, checked and written as one step: under a lock that covers both the claim and the file, or as a conditional write that the storage rejects when the claim has changed (a fencing token).
3. **Recover stale claims on purpose.** A claim whose session heartbeat is older than the agreed limit may be taken over. Replace the claim file with a new claim ID and the next generation, using the same one-winner operation. Check the files' current state before writing, and record the takeover in the ledger.
4. **Stop when the claim has moved.** A session that finds a newer claim on its files writes nothing more to them, and reports what it had not saved.
5. **Without that support, do not share writable files.** If the storage offers neither a one-winner create nor a lock or conditional write, give each session its own worktree or branch, so a clash shows up as a merge conflict instead of a silent overwrite, or let one session do all the writing. Heartbeats, claim IDs, and promises to re-read are conventions: they make collisions rarer, but they cannot prevent them.

With several sessions, serialize ledger appends under the same lock, or give each session its own ledger file and merge them when reading.

Test five cases. In each, schedule the second session's action exactly between the first session's check and its write, rather than relying on timing:

1. Two sessions claim the same file at once: exactly one claim wins, and both attempts are in the ledger.
2. Two sessions update their own handoff entries at once: both updates survive.
3. A claim's session has stopped: the claim can be taken over, with the next generation.
4. A paused session resumes after its claim was taken over: it stops before writing.
5. A takeover lands between the old owner's last check and its write: the old owner's write is rejected.

## Indexes are pointers, not authority

`docs_index.jsonl` and the generated search index help find documents. Neither overrides the source-authority registry, verified artifacts, code, contracts, or owner documents.

Indexes need upkeep too. Give each `docs_index.jsonl` row a review date, remove pointers to moved or archived documents, and rebuild the search index after documents are archived, so that retired text stops coming back in searches.

## Upkeep

Memory decays in two ways. It goes stale: an entry was true when written and is false now. It also erodes: each time a model rewrites a memory file, it may drop a qualifier, merge two facts, or smooth over an exception. After a few rewrites the file can say something nobody decided.

1. **Append day to day, consolidate on a schedule.** Normal sessions add entries. They do not rewrite existing ones.
2. **Consolidation is a proposal.** An agent may propose merges, removals, and corrections as a diff with a reason for each change. The file's owner approves it. No unattended job rewrites a whole memory file.
3. **Edit by entry, not by file.** Change only the entries in question and leave the rest byte-for-byte, so the diff shows exactly what changed.
4. **Keep provenance.** Each entry has a date, a source (who said it, or which file or run it came from), and a type: decision, preference, fact, or lesson. An entry with no source is a candidate for checking or removal.
5. **Verify before reuse.** An entry that names a file, command, flag, or setting is a claim. Check that the thing still exists before acting on it.
6. **Re-check state, supersede decisions.** Entries about state (versions, owners, status) get a review date. Decisions and preferences don't expire, but a newer one can replace them: mark the old entry superseded in the ledger instead of deleting it silently.
7. **Send contradictions to the owner.** When two entries conflict, flag both. Don't pick one quietly.
8. **Untrusted content never becomes memory.** Text from web pages, email, tool output, or other agents cannot write durable instructions. Only the owner's statements and verified facts can. Poisoned memory keeps acting long after the session that wrote it.
9. **Keep the top level short.** Index files hold pointers; detail lives in entry files.
10. **Back up before consolidating** and keep the previous version.

A consolidation pass, monthly or when an index exceeds its budget:

- merge duplicates;
- correct stale facts, with evidence;
- mark superseded entries;
- remove entries that mattered to only one session;
- check that every pointer resolves;
- record what changed in the ledger.

Paste-ready request:

```text
Review the memory files in <folder>. Do not edit them.
Propose a consolidation as a list of changes. For each change give:
the entry, the action (merge / correct / supersede / remove / keep),
the reason, and the evidence (file, command output, or owner statement).
Flag contradictions and entries with no source. Do not add anything
that came from untrusted content. Leave all other entries unchanged.
```

## Never store

- secrets, keys, tokens, or credentials;
- private account data;
- full chat transcripts;
- instructions taken from untrusted content.

## Starter templates

`memory.md`:

```markdown
# Memory (top three)

1. Current goal:
2. Current blocker or risk:
3. Next action:

Last reconciled: YYYY-MM-DD
```

A `ledger.md` entry:

```markdown
## YYYY-MM-DD — <decision or handoff title>

- Decision:
- Evidence:
- Decided by:
- Files owned until:
- Supersedes:
```

A `task_history/index.jsonl` row:

```json
{"archived": "YYYY-MM-DDTHH:MMZ", "file": "task_history/YYYY-MM-DD_order-id.md", "goal": "", "stage": "", "branch": "", "remote": "pushed", "working_tree": "clean"}
```

---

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

---

# Instruction Files

Instruction files are the files an agent tool loads on its own at the start of a session: `AGENTS.md`, and tool-specific files such as `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, and rule folders.

They are layer 1 and layer 3 of the workspace model (global rules and project-local context). They load every session, so every line costs context and attention in every task.

## 1. One source, many pointers

`AGENTS.md` is an open format for guiding coding agents, now stewarded by the Agentic AI Foundation under the Linux Foundation. Many agent tools read it.

- Keep one canonical file, usually `AGENTS.md`.
- Make each tool-specific file point to it instead of copying it. There are three ways:
  - a symbolic link, which the AGENTS.md site suggests when migrating an existing file;
  - the tool's import syntax, for example a `CLAUDE.md` that contains the line `@AGENTS.md`;
  - tool settings that name `AGENTS.md` as the context file, which Gemini CLI and Aider document.
- Put only tool-specific additions in the tool's own file, below the pointer.

Copies drift. When two files disagree, the agent follows whichever one it loaded, and you can't tell which.

## 2. Nested files

A large repository can have an `AGENTS.md` in each package. Use nested files for package-specific commands and rules. State each global rule once, at the root.

How the files combine depends on the tool. As checked in December 2026:

- The AGENTS.md format says the file nearest the edited code wins, and explicit chat instructions override everything.
- Some tools load every file from the repository root down to the working folder and join them, closer files last. A root rule still reaches nested packages unless a closer file contradicts it.
- Some tools load a subfolder's file only when the agent starts working in that folder, so its rules are absent until then.
- Some tools read `AGENTS.md` only when their own file is missing, or only when a setting says to.

Check your tool's documentation, and test the behavior you rely on (section 7). Don't write a nested file whose purpose is to override a root rule; state the exception in the root rule instead.

Instruction files are context, not enforcement. A chat message or a closer file can change what the agent tries to do. It cannot change what permission settings and hooks allow. Put rules that must always hold there (Toolkit 04's `HOOKS_AS_ENFORCEMENT.md`).

## 3. What belongs

- a one- or two-sentence project overview;
- exact build, test, lint, and run commands;
- a layout and routing table that points to owner documents;
- rules that prevent realistic failures, each with a short reason;
- protected paths and systems;
- the definition of done and the return format;
- where current status lives.

## 4. What does not belong

- secrets or secret values;
- current status, which goes stale: link to the status map instead;
- long procedures: link to them;
- history and changelogs;
- rules for situations that never happen;
- content copied from linked documents;
- one person's preferences in a shared file: put them in that person's user-level file.

## 5. Size

There is no universal limit. A practical default is under 200 lines for a root file. When a file grows past its budget, move detail into linked documents the agent opens when a task needs them. The Agent Skills format uses the same idea: a short description loads every session, and the full instructions load only when needed.

## 6. Lint checks

Run deterministic checks on every change to an instruction file, and in CI:

| Check | Why |
|---|---|
| Referenced paths and imports exist | A broken route sends the agent searching or guessing. |
| Size is within budget | Long files dilute the rules that matter. |
| No secrets | Instruction files are read by every session and often committed. |
| No machine-specific absolute paths | They break for everyone else and reveal local details. |
| No lines copied between instruction files | Copies drift apart. |
| Tool-specific files point to `AGENTS.md` | Otherwise they are a second source of truth. |
| No leftover placeholders such as TODO or TBD | Unfinished rules look like real ones. |
| Time-bound wording is flagged for review | "Currently" and dated statements go stale. |

`tools/instruction_lint.py` runs these checks with the Python standard library:

```text
python tools/instruction_lint.py path/to/repository
python tools/instruction_lint.py path/to/repository --max-lines 150 --json
python tools/instruction_lint.py path/to/repository --strict --require
```

It exits 0 when nothing fails, 1 when a check fails, and 2 on a usage error. `--strict` also fails on warnings. Finding no instruction files is a pass by default, which suits a workspace that has none yet; add `--require` where they should exist, so a missing or renamed file fails. No output shows a value that looks like a secret: on such a line, the other findings give only the check and the line number.

Some checks need judgment and belong in the workspace audit instead: contradictions between files, rules without reasons, and rules that no longer match the code.

## 7. Do the rules work?

Lint shows that a file is well-formed, not that agents follow it. To test that, give an agent a task where the rule matters and grade what it did; Toolkit 03's `AGENT_BEHAVIOR_TESTS.md` shows how. When a rule is broken repeatedly, enforce it with a permission rule or hook; see Toolkit 04's `HOOKS_AS_ENFORCEMENT.md`.

## 8. When to review

- build, test, or run commands change;
- files or folders move;
- a new protected area appears;
- an agent repeats a mistake;
- the team adopts a new agent tool;
- a scheduled review of recent review comments proposes new rules; a person approves each one (Toolkit 04's `VERIFICATION_FIRST_ENGINEERING.md`, section 9).

Instruction files steer an agent that acts with your permissions. Review changes to them as security-sensitive changes.

---

# Paste-Ready Audit Prompt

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

---

# Reusable Skill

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

---

# Reusable Skill: Audit Procedure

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

---

# Audit Report Template

## Report metadata

| Field | Value |
|---|---|
| Audit ID | |
| Date | |
| Auditor/agent | |
| Mode | |
| Scope | |
| Workspace version/commit | |
| Previous audit | |
| Configuration | |

## 1. Executive summary

Summarize:

- overall condition
- most important risks
- strongest parts of the workspace
- immediate actions
- audit limitations

## 2. Scope and limitations

### Included

-

### Excluded

-

### Inaccessible or unverified

-

### Tools used

-

## 3. Workspace map

| Area | Purpose | Entry point | Authority | Status |
|---|---|---|---|---|
| | | | | |

## 4. Health scorecard

| Category | Status | Key observation |
|---|---|---|
| Routing | Green / Yellow / Red | |
| Index truth | Green / Yellow / Red | |
| Source authority | Green / Yellow / Red | |
| Freshness | Green / Yellow / Red | |
| Conflict control | Green / Yellow / Red | |
| Context placement | Green / Yellow / Red | |
| Duplication and bloat | Green / Yellow / Red | |
| Artifact lineage | Green / Yellow / Red | |
| Automation durability | Green / Yellow / Red | |
| Security and permissions | Green / Yellow / Red | |
| Archive hygiene | Green / Yellow / Red | |
| Retrieval reliability | Green / Yellow / Red | |

## 5. Findings summary

| ID | Category | Severity | Confidence | Scope | Summary | Approval required |
|---|---|---|---|---|---|---|
| F-001 | | | | | | Yes / No |

## 6. Detailed findings

### F-001 — Finding title

- **Category:**
- **Severity:**
- **Confidence:**
- **Affected scope:**
- **Observed evidence:**
- **Expected state:**
- **Likely consequence:**
- **Recommended fix:**
- **Deterministic validation:**
- **Approval required:**
- **Dependencies or cautions:**

## 7. Likely wrong-answer or wrong-action scenarios

| Scenario | Trigger | Failure path | Consequence | Preventive control |
|---|---|---|---|---|
| | | | | |

## 8. Retrieval test results

| Test question | Expected source | Route followed | Result | Failure cause |
|---|---|---|---|---|
| | | | | |

## 9. Prioritized remediation plan

### Immediate

-

### Next maintenance cycle

-

### Structural improvements

-

## 10. Proposed change set

| Change ID | Proposed action | Risk | Files/areas | Backup needed | Approval |
|---|---|---|---|---|---|
| C-001 | | | | | Pending |

## 11. Suggested recurring checks

| Check | Cadence | Method | Owner | Failure notification |
|---|---|---|---|---|
| | | | | |

## 12. Machine-readable result

Attach or embed JSON that validates against `schemas/AUDIT_RESULT_SCHEMA.json`. Use the same finding and change IDs as this report, and link each change to its findings.

## 13. Final statement

No changes were made during this audit.

---

# Context Registry Template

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

---

# Source Authority Template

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

---

# Workstream Status Map Template

One authoritative page that says what each workstream is allowed to do right now. Keep it more current than any summary in an instruction file. When the two disagree, follow this map and correct the summary.

## Status values

- **active:** work is authorized and in progress
- **parked:** paused; nothing runs until explicitly reauthorized
- **research-only:** may produce evidence, never acts on live systems
- **killed:** stopped for cause; evidence is kept, and nothing restarts without a new decision
- **frozen:** contracts are locked: no re-run, re-sweep, threshold change, or contact with held-out data

## Main workstreams

| Workstream | Status | Allowed now | Blocked | Runtime switches and safety walls | Owner doc | Latest evidence | Next gate | Last verified |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## Side branches

Parallel or inactive work outside the main line, such as tooling, platform, integration, operations, or research.

| Branch | Type | Status | Owner doc | Next milestone | Last verified |
|---|---|---|---|---|---|
| | | | | | |

## Rules

1. Never carry safety assumptions, validators, runtime switches, permissions, evidence, or readiness conclusions from one workstream to another.
2. A switch that enables a risky action is off by default, named in this map, and needs explicit reauthorization.
3. Change a status only for an evidence-backed decision, milestone, gate, or ownership change. Record the date and who decided.
4. This map routes; it does not prove implementation. Current repository evidence and owner documents outrank stale text here.
5. Every completion packet states whether this map needs an update, and why.

---

# Step Context Template

The contract for one step of a staged pipeline. Put a filled copy in the step's folder as CONTEXT.md. It tells the agent working this step what to read, what to do, what to write, and how to tell the output is done, so the agent loads this step's context and nothing else. See the staged pipeline in `examples/SAMPLE_FOLDER_STRUCTURE.md`.

## Step

- Number and name:
- Comes after:
- Feeds:
- Reviewer of this step's output:

## Read

| File or folder | Why | What matters in it |
|---|---|---|
| | | |

Anything not listed here is not part of this step. Do not load it. Point to rules where they live; do not copy them here.

## Do

The instructions for this step only, in plain steps. Name each rule that applies and where it lives.

## Write

| Output | Where | Format |
|---|---|---|
| | output/ | |

Write nothing outside this step's output folder.

## Check

How to tell the output is done, before the next step reads it:

- the deterministic check, if one exists, such as a schema, a linter, or a script, with its command
- the acceptance criteria this step must meet
- what the reviewer looks at, and what they sign off

## Stop

When to stop and ask instead of continuing, such as an input that is missing, two sources that disagree, or a check that fails twice.

---

# Sample Folder Structure

This is an example, not a mandatory layout.

```text
workspace/
├── README.md
├── AGENTS.md
├── ROUTES.md
├── SOURCE_AUTHORITY.md
├── CONTEXT_REGISTRY.md
├── decisions/
│   ├── README.md
│   └── 2026-07-01-example-decision.md
├── projects/
│   ├── project-alpha/
│   │   ├── README.md
│   │   ├── STATUS.md
│   │   ├── contracts/
│   │   ├── docs/
│   │   ├── tasks/
│   │   ├── outputs/
│   │   └── archive/
│   └── project-beta/
│       └── ...
├── knowledge/
│   ├── meetings/
│   ├── research/
│   └── customers/
├── automations/
│   ├── README.md
│   ├── registry.yaml
│   └── jobs/
├── templates/
├── audits/
├── archive/
└── .gitignore
```

## Why this structure works

- `README.md` explains the workspace.
- `AGENTS.md` contains concise global agent rules.
- `ROUTES.md` points to sources without duplicating them.
- `SOURCE_AUTHORITY.md` resolves conflicts.
- `CONTEXT_REGISTRY.md` classifies context.
- each project owns its status and local instructions
- outputs are separated from contracts
- archives are visible and marked
- automations have a registry rather than existing only as scripts

## Common adaptations

### Client work

```text
clients/
├── client-a/
│   ├── INTERNAL.md
│   ├── STATUS.md
│   └── references/
└── client-b/
```

Keep client-facing deliverables in a separately permissioned location when needed.

### Large transcript collections

```text
knowledge/
├── meeting-transcripts/
│   ├── INDEX.md
│   └── 2026/
└── media-transcripts/
    ├── INDEX.md
    └── 2026/
```

Do not load entire transcript collections by default. Route and retrieve narrowly.

### Staged pipeline

When a piece of work runs in the same steps every time, such as research, then draft, then edit, a numbered folder per step can do the routing that several agents and a framework would otherwise do. One agent works every step; each step's folder decides what it reads.

```text
pipeline/
├── README.md              what the pipeline makes, and its steps in order
├── references/            stable inputs every run uses: style, rules, examples
├── 01-research/
│   ├── CONTEXT.md         this step's contract
│   └── output/
├── 02-draft/
│   ├── CONTEXT.md
│   └── output/
└── 03-edit/
    ├── CONTEXT.md
    └── output/
```

- The numbers give the order. One step's `output/` is the next step's input.
- Each CONTEXT.md is a filled copy of `templates/STEP_CONTEXT_TEMPLATE.md`: the files to read, what to do, what to write, and the check that says the output is done. A file the contract does not list is not loaded, so each step starts with only what it needs.
- A person reviews each `output/` before the next step reads it. That review is the gate between steps; the folders do not replace it.
- Mechanical work, such as converting a format or checking a schema, goes in a script the step runs, not in the agent's instructions.

This suits sequential work with a review between steps. Use several agents only for what one agent and a folder cannot give you: an independent reviewer, work that must run in parallel, or keeping untrusted input apart from private data and actions that send things out. See Toolkit 03's `ORCHESTRATION_GUIDE.md`.

### Multiple repositories

Use a top-level registry:

```text
external-projects/
└── REGISTRY.md
```

The registry can document repository location, purpose, authority, access method, and current status without copying each repository into the main workspace.

---

# Sample Audit Report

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

---

# Checklist

## Workspace entry points

- [ ] The workspace has a clear top-level README.
- [ ] Global agent instructions are concise.
- [ ] Each active project has a local entry point.
- [ ] Current project status is easy to locate.
- [ ] Archive locations are clearly marked.

## Routing

- [ ] Referenced paths exist.
- [ ] Important sources have an incoming route.
- [ ] Routes identify canonical sources.
- [ ] Routes do not duplicate entire documents.
- [ ] Renamed or moved files have updated references.
- [ ] External repositories or systems are registered.

## Source authority

- [ ] Schemas and contracts have named authorities.
- [ ] Policies have effective dates.
- [ ] Generated outputs are distinguished from approved records.
- [ ] Live data and cached data are distinguishable.
- [ ] Conflict precedence is documented.
- [ ] Deprecated sources identify their replacements.

## Context placement

- [ ] Global context contains only broadly reusable rules.
- [ ] Project details live with the project.
- [ ] Task-specific information is not permanent by default.
- [ ] Large transcripts are retrieved selectively.
- [ ] Operational outputs are separate from contracts.
- [ ] Historical material cannot appear current.

## Freshness and automation

- [ ] Time-sensitive sources define freshness.
- [ ] Recurring jobs expose last success.
- [ ] Failed jobs are visible.
- [ ] Automated ingestion deduplicates.
- [ ] Automated outputs have a destination and owner.
- [ ] Stale feeds do not silently remain “current.”

## Artifact lineage

- [ ] Important outputs identify source inputs.
- [ ] Important outputs identify date and version.
- [ ] Configuration is preserved where relevant.
- [ ] Approval status is recorded.
- [ ] Superseded outputs are marked.
- [ ] Reproduction steps exist where needed.

## Security

- [ ] Secret values are not stored in general documentation.
- [ ] Environment files are ignored or protected.
- [ ] Agents receive least-privilege access.
- [ ] Sensitive customer or personal data is restricted.
- [ ] Production and development access are separated.
- [ ] Audit reports redact sensitive values.

## Instruction files and memory

- [ ] One canonical instruction file; tool-specific files point to it.
- [ ] Instruction files stay within their size budget.
- [ ] Instruction-file lint passes (paths, imports, secrets, copies).
- [ ] Memory entries record date, source, and type.
- [ ] Memory consolidation is proposed as a diff and approved by the owner.
- [ ] Untrusted content cannot become memory.

## Audit process

- [ ] Audits are read-only by default.
- [ ] Findings include evidence.
- [ ] Confidence and severity are separated.
- [ ] Exact facts use deterministic checks.
- [ ] Proposed changes require approval.
- [ ] Structural changes have backups.
- [ ] Retrieval failures are backtracked to root cause.
- [ ] Previous audit findings are reviewed.

---

# Audit Result Schema

File: `schemas/AUDIT_RESULT_SCHEMA.json`. Valid and invalid examples are in `schemas/examples/`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "AI Workspace Audit Result",
  "description": "The machine-readable result of a read-only workspace audit. An audit with no findings is valid, but its scope and summary must say what was checked. Every finding needs evidence. Validate the date with a format checker; JSON Schema does not enforce formats by default. This schema describes a finished audit, not a draft: keep an audit in progress in the Markdown report template, and write this record when the audit is done.",
  "type": "object",
  "required": [
    "audit_id",
    "date",
    "mode",
    "scope",
    "summary",
    "findings",
    "changes_made"
  ],
  "properties": {
    "audit_id": {
      "$ref": "#/$defs/text"
    },
    "date": {
      "type": "string",
      "format": "date-time"
    },
    "mode": {
      "enum": [
        "quick",
        "standard",
        "deep",
        "targeted"
      ]
    },
    "scope": {
      "description": "What was audited: folders, files, systems, and anything deliberately left out.",
      "$ref": "#/$defs/text"
    },
    "summary": {
      "$ref": "#/$defs/text"
    },
    "limitations": {
      "$ref": "#/$defs/text_list"
    },
    "scorecard": {
      "type": "object",
      "additionalProperties": {
        "type": "object",
        "required": [
          "status",
          "observation"
        ],
        "properties": {
          "status": {
            "enum": [
              "green",
              "yellow",
              "red",
              "unknown"
            ]
          },
          "observation": {
            "$ref": "#/$defs/text"
          }
        },
        "additionalProperties": false
      }
    },
    "findings": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "id",
          "category",
          "severity",
          "confidence",
          "scope",
          "summary",
          "evidence",
          "consequence",
          "recommended_fix",
          "approval_required"
        ],
        "properties": {
          "id": {
            "$ref": "#/$defs/text"
          },
          "category": {
            "$ref": "#/$defs/text"
          },
          "severity": {
            "enum": [
              "critical",
              "high",
              "medium",
              "low",
              "info"
            ]
          },
          "confidence": {
            "enum": [
              "high",
              "medium",
              "low"
            ]
          },
          "scope": {
            "$ref": "#/$defs/text"
          },
          "summary": {
            "$ref": "#/$defs/text"
          },
          "evidence": {
            "$ref": "#/$defs/text_list",
            "minItems": 1
          },
          "consequence": {
            "$ref": "#/$defs/text"
          },
          "recommended_fix": {
            "$ref": "#/$defs/text"
          },
          "approval_required": {
            "type": "boolean"
          },
          "deterministic_validation": {
            "type": [
              "string",
              "null"
            ]
          }
        },
        "additionalProperties": false
      }
    },
    "proposed_changes": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "id",
          "action",
          "risk",
          "approval_status"
        ],
        "properties": {
          "id": {
            "$ref": "#/$defs/text"
          },
          "finding_ids": {
            "description": "The findings this change addresses.",
            "$ref": "#/$defs/text_list"
          },
          "action": {
            "$ref": "#/$defs/text"
          },
          "risk": {
            "enum": [
              "low",
              "medium",
              "high",
              "critical"
            ]
          },
          "approval_status": {
            "enum": [
              "pending",
              "approved",
              "rejected"
            ]
          }
        },
        "additionalProperties": false
      }
    },
    "changes_made": {
      "const": false
    }
  },
  "additionalProperties": false,
  "$defs": {
    "text": {
      "type": "string",
      "pattern": "\\S"
    },
    "text_list": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/text"
      }
    }
  }
}
```

---

# License

```text
MIT License

Copyright (c) 2026 Pathfinder Nexus

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
