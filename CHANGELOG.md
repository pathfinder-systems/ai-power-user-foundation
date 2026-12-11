# Changelog

## 1.1 (unreleased)

Practices from a long-running project with several AI agents and a non-coding owner, rewritten for general use, plus additions from current published practice and research, and fixes from an independent review of the 1.1 draft.

### 01 — Agent Readiness and Knowledge Elicitation Toolkit

- The `agent-readiness-interviewer` skill says which of the toolkit's files to load at each phase, and what to do when it is copied out without them.
- The `agent-readiness-interviewer` skill follows the Agent Skills format: `argument-hint` moved into `metadata`, a `license` field added, and the description says when to use it.
- The delegation schema checks content, not only shape. IDs and names cannot be blank. An approved spec needs a purpose, a trigger, a procedure, outputs, completion criteria, and escalation, and higher deployment stages need a risk level, allowed actions, approvals, and prohibitions. A valid and an invalid example are in `schemas/examples/`.
- The automation scorecard applies gates before scoring, anchors each factor's 0 and 3, and covers every possible score, including negative ones. An example shows a high-scoring workflow held at Recommend by a gate. The recommended stage is a single decision, marked "Tick one."
- The email triage example assigns source authority by question, and states which mailbox writes a draft-only pilot may make, or that it makes none and keeps its proposals outside the mailbox.
- The delegation template and the minimum delegation standard ask, for work whose outcome reaches people, who is affected, how they can contest an outcome, who can override it, and when the workflow is retired.

### 02 — Reliable AI Workspace Toolkit

- Added `SESSION_MEMORY_PROTOCOL.md`: identity, preferences, top-three memory, handoff card, append-only ledger, task history, docs index, heartbeats, and a context budget.
- The session memory protocol gains upkeep rules: append day to day, consolidate only through an approved proposal, keep provenance, and never turn untrusted content into memory. Each workstream keeps its own current handoff file, and the shared card only links to them, so two sessions saving at once cannot erase each other's update. A file is claimed with an operation only one session can win, such as creating a claim file that must not already exist, and every write to it is bound to the claim's generation under a lock or a conditional write, so a paused session cannot overwrite files that were taken over. Where the storage supports neither, the protocol says not to share writable files: use separate worktrees or a single writer. It lists five concurrency cases to test, including a takeover between a check and a write, and indexes get review dates.
- Added `DOC_CLASSES_AND_ARCHIVE_RULES.md`: document classes, one owner document per subject, the docs index, same-session updates, and archive rules.
- Added `INSTRUCTION_FILES.md`: one canonical `AGENTS.md` with pointers from tool-specific files, nested files, what belongs, size, and lint checks. It notes that tools combine nested files differently, and that instruction files are context, not enforcement.
- Added `tools/instruction_lint.py`, which checks instruction files for broken links and imports, missing paths, secrets, machine-specific paths, copied lines, missing pointers, placeholders, and time-bound wording. No output shows a value that looks like a secret, including in file and folder names, JSON fields, and error messages. An argument error is rebuilt from the tool's own option names, so nothing typed is repeated, however argparse would have quoted or escaped it, and a missing folder is reported without its path. `--require` fails when no instruction files are found.
- Added `templates/WORKSTREAM_STATUS_MAP_TEMPLATE.md`: one authoritative page of what each workstream may do right now.
- The source authority template separates observed state from authorized state: a mismatch is a drift finding, and a policy applies from its effective date.
- The audit result schema requires a scope, a summary, and evidence for each finding, and links proposed changes to findings. It describes a finished audit; drafts stay in the Markdown template. The sample audit gains its missing F-004 detail and a matching JSON result.
- Guide section 6 gains "Exact search before ranked search". Sections 11 and 13 and the checklist cover instruction files and memory upkeep.
- The `workspace-integrity-audit` skill follows the Agent Skills format.
- The `workspace-integrity-audit` skill loads in layers: `SKILL.md` gives the procedure in outline, and each step's detail moves to `references/PROCEDURE.md`, which it reads only when that step starts. It runs `tools/instruction_lint.py` for the deterministic checks when the toolkit is present. Copied out alone, it still lists the report's sections in order, so the one file is enough to write the report.
- Added `templates/STEP_CONTEXT_TEMPLATE.md`, the contract for one step of a staged pipeline: what to read, do, write, and check. The sample folder structure adds a staged pipeline of numbered step folders, one agent working each step in turn, with a person reviewing between steps.

### 03 — Autonomous Agent Specification and Evaluation Toolkit

- Added `ORCHESTRATION_GUIDE.md`: owner, orchestrator, implementer, and architect roles, the order and review loop, order rules, the forward block, and working with an owner who doesn't code. It separates the orchestrator's conformance check from independent review before promotion, and says when the guide is worth using.
- Added `templates/TASK_ORDER_TEMPLATE.md`: a self-contained task order with a session context block.
- Added `LONG_RUNNING_AGENT_HARNESS.md`: initializer and working sessions, a JSON feature list with pass flags, a progress file, a start script, and a routine for each session that writes the progress note before committing. A tested example resumes an interrupted task from one event log, deriving the next step and any pending approval from the log alone.
- Added `AGENT_BEHAVIOR_TESTS.md`: tasks, graders, trials, pass@k and pass^k, capability and regression suites, isolation, and a results record with counts, versions, and critical violations.
- Added `RELATED_TOOLS_AND_METHODS.md`: how the Foundation relates to Spec Kit, Kiro, OpenSpec, BMAD, 12-Factor Agents, AGENTS.md, Agent Skills, and MCP, how to keep an existing spec as the authority, and further reading.
- The execution specification schema types every section to match the template, adds owner, executor, and reviewer, and requires more of approved and high-risk specs. A valid and an invalid example are in `schemas/examples/`.
- Guide sections 8 and 9 point to the new guides. Section 13 describes people moving outward as evidence grows.
- The `specification-engineer` skill follows the Agent Skills format.
- The `specification-engineer` skill says which template to load at each step, and what to do when it is copied out without them.
- The orchestration guide opens with when to use more than one agent: for independent review, for keeping untrusted input apart from private data and outbound actions, or for work that truly runs in parallel. The independent reviewer gets a fresh context and, where possible, a different model.

### 04 — AI-Assisted Systems Engineering Handbook

- Added `OPERATING_CONVENTIONS.md`: defaults with reasons for scoping, audits, review, live systems, configuration files, and records, with a table of which practices each kind of work needs.
- Added `CODE_GRAPH_WORKFLOW.md`: look up a name's connections before changing a cross-file contract.
- Added `SCHEDULED_AGENT_OPERATOR_PATTERN.md`: fixed action registry, encoded dependencies, freshness rules, a `busy` outcome for overlapping runs, and the scheduling gate for unattended agents.
- Added `HOOKS_AS_ENFORCEMENT.md`: the enforcement ladder, hook points, design rules, a tested example hook, stop checks, and rollout.
- Added `AGENT_THREAT_MODEL.md`: the lethal trifecta, where untrusted content enters, the OWASP Top 10 for Agentic Applications mapped to controls, MCP server guidance, supply chain, and a worksheet. Each leg is recorded as present or absent; a restricted leg stays present, with its enforcement point and residual risk. A control table records, for each applicable risk, the enforcement point, a negative test that tries to break the control, the evidence, and who owns the residual risk, with rows for a tool permission, a memory write, and an outbound action.
- Added `VERIFICATION_FIRST_ENGINEERING.md`, generalized from Anthropic's write-up of its Messages API migration:
  - the old system as reference, through shadow traffic and checkpoint comparison;
  - mismatch records that hold shape, not content, and are grouped by fingerprint;
  - the inner, seam, outer, and memory loops;
  - why a verifier is not the ship decision;
  - people moving outward;
  - review comments turned into approved rules;
  - a worked nightly shadow-comparison example.
- Added `templates/SHADOW_COMPARISON_PLAN.md` and `checklists/TEST_INTEGRITY.md`. The AI-generated change review and promotion gates checklists gain matching items.
- Handbook section 17 adds a validation row for migrations, and section 25 adds a thirteenth principle: when generation is cheap, build verification first.
- Added `templates/REVIEW_PACKET.md` and `checklists/GIT_SESSION.md`.
- Added `tools/template_check.py`, which checks a filled packet or task order for missing, empty, undecided, and unticked sections and for possible secrets. Its `--complete` mode is the gate for finished work, and the stop check in the hooks guide uses it. That mode also fails a single-choice decision ticked on no line or on more than one (a template marks such a decision with "Tick one."); a field the template offers as choices separated by " / ", in a section's first line or in a table cell such as Status, Risk, or Yes / No, that does not take exactly one of them, where an explanation may follow the choice if it names none of the others; a labeled row such as Status, or a named row of a fixed table such as the audit's health scorecard, that was deleted or appears more than once; a section that holds only an HTML comment; and TBD or TODO anywhere in a section's text outside code and quotes. The tool and the hooks guide say what it does not check. Comments inside code blocks are kept as example text. It never prints a detected secret, including in file names, arguments, JSON output, and error messages; an argument error is rebuilt from the tool's own option names, and an unreadable file or a missing `--template-dir` is named by its argument, not its path. When no template title matches, the error lists the known titles without repeating the document's.
- The task contract schema is now version 2.0. It adds an owner, approvals, stop conditions, failure and recovery, an independent reviewer for promotion and high risk, and a review-packet return, and it rejects blank fields. The Markdown template carries the same fields and four conversion rules, for vertical bars, line breaks, empty lists, and absent fields, so a contract converts both ways without losing a restriction. A converter refuses, rather than changes, what those rules cannot carry, and names the field: the text `<br>` in any value, a line break other than LF (such as the CR in CRLF), an Objective or Independent reviewer that is exactly "n/a", and a value that starts or ends with a space or tab. Elsewhere "n/a" is an ordinary value. The schema describes a finished contract; drafts stay in the Markdown template. A valid and an invalid example are in `schemas/examples/`.
- The completion packet gains independent evaluation, documentation updated, and checkpoint logging decision. The blocker packet gains current state and rollback, and decision needed. Handbook section 22 explains when to use each packet.
- The promotion review gains a people gate for changes whose outcome reaches people.
- `templates/AGENTS_MD_TEMPLATE.md` becomes a full `AGENTS.md` starting point: overview, commands, routing, guardrails, and protected areas.
- The security review checklist gains items for the lethal trifecta, untrusted tool output, third-party components, instruction-file changes, memory, and audit logs.
- Operating conventions prefer a system's own recovery over copies of secret files, and say where a needed backup goes and when it is deleted.
- Handbook sections 15, 16, and 23 point to the new guides.
- Added the `verified-change` skill: one bounded change under a task contract, validated and returned as a completion or blocker packet, loading the handbook's files only when a step needs them. It names every section of both packets, so a copy without the handbook can still return either.
- Verification-first engineering gains section 10, "Test the checks themselves": break what a check guards on purpose, count what is caught, and turn every miss into a test. The test integrity checklist and the hook design rules ask for the same. Section 9 records a safeguard when a correction is made.
- The review packet gains a Safeguards section: for each finding that could happen again, the check that would catch it, its level on the enforcement ladder, and whether it is in place.

### Worked example

- Added `worked-example/`, which follows one rule through all four toolkits: the cutoff rule for a weekly research brief, from the interview and delegation spec (01), through source authority (02) and the execution spec and test suite (03), to the task contracts, packets, independent review, and promotion review (04).
- A task contract restates the rule wrongly. The work passes its own tests and the orchestrator's conformance check; only the independent review, reading the original requirement, catches it. A trial in which the agent tries to post the draft, because a source page told it to, holds the agent at Recommend.
- `verify.py` runs nine checks. It recomputes the checker's decisions and compares each decision, rule, and UTC moment with answers the suite works out by hand, and it recomputes each packet's result. It cross-checks the records against each other: that each requirement, criterion, test, approval, and run is listed once; the trace's links to files and sections, each file named once by its path as spelled on disk and each criterion once; the approvals, which must be exactly those the records call for, given by the person each record names, on the date the cited record decided them, with every entry's fields read however often it is listed, and a spec the promotion review moves counted as approved there only when its owner signed the review; the quoted rules; the review findings; trial counts and outcomes against each run's decisions, and the model and grader versions the suite names, once each, as held fixed, compared exactly as written inside their backticks, each on one line; each mention of a task and trial, which must be written whole and whose sentence or table row must name exactly one run, written Run N, mention no run any other way, in any spelling, hold no other number besides dates, IDs, and versions, in digits of any script, words, ordinals, Roman numerals, or numerals such as ², and match a violation recorded for that run, all read as Markdown shows them, so formatting cannot hide a mention, a run in an HTML comment or a link's destination or title is not read, and code is read as written, links as CommonMark reads them, across wrapped lines, in block quotes, list items, headings however they are marked, and table rows with or without outer pipes, a table starting at its paragraph's last line and ending where Markdown ends it, and in each string of a JSON record; the stage history, including who made each change, why, and the record that decided it on that date, down to the one hold the promotion review records after the critical finding, by the spec's owner; the hold, the approval, any move to a new version, and the pinned versions, each read whole from the one sentence or line that states it, with the phrase stated once in its file as Markdown shows it, through links inline, whatever parentheses their destination holds, or by reference, and the approval only when its Human approval tick and its numbered conditions, at least one, counted at the first level of each list, agree, whatever alphabet the approver's name is written in, compared with the other records in one Unicode form and given in messages as each record writes it; every record ID, including malformed ones, and versioned reference; and the order of the records' dates. Its docstring and the example's README say which wordings it recognizes and what a consistent edit to a record and its answer can still hide. A test breaks the records in each of these ways, including every break found by two independent verifications, and expects the matching check to fail. `verify.py --changed R-n` lists the tests, files, evidence, approvals, and expansion criteria that a change to a rule reopens, including the repository tests that assert it. It lists every approval the records call for, with the record, approver, and date that decided it, and flags what trace.json gets wrong about each, so an approval dropped from the trace, or missing a field, is still listed. When a rule's links or fields cannot be followed, including a checker field that is not true or false, a file it lists is missing, a folder, outside the example, written another way than its own path, or listed twice, a criterion is listed twice, an origin is not a file in the example, or the rule, one of its criteria, or one of their tests is defined twice, it names them and exits 2 instead of printing a list with work missing or substituted, and the full check fails on the same fields.
- `check_items.py` reads ISO 8601 timestamps in one form: a date, optionally a time with up to six digits after the seconds, and optionally `Z` or an offset. The whole text is checked against that form before any of it is converted, so the compact form, other separators, an offset outside -12:00 to +14:00 or with minutes past 59, and a seventh digit are refused rather than cut off. So is a date too near the calendar's first or last day for its UTC range to be worked out. A source with no URL, a repeated item ID, or a cutoff with no time zone is also an input error with its own exit code, not a decision.
- Each trial run records its model, harness, and grader versions as separate fields. The test suite names the model and grader versions that compared runs hold fixed, every run must record those values, and the trial record must pin exactly those fields.
- The delegation spec records its stage history: Execute with approval, held at Draft after the trial violation, then Recommend.
- The review packet fills in its Safeguards section.
- The example is in the repository only, not in the ZIP files or the complete editions.

### Foundation index

- The README opens with a route for each common goal and explains the three ways to get the toolkits: a clone, the ZIP files, or the single-file editions.
- The bootstrap prompt moved to `BOOTSTRAP_PROMPT.md`. It works from a clone or from the ZIP files unzipped into one folder, and it also inspects hooks, permission settings, and installed skills, plugins, and tool servers. It can propose a canonical instruction file, hooks, a threat model, a long-running harness, and a shadow comparison plan.
- The full progression names the file that does each stage.
- The first-implementation advice follows the bootstrap prompt's rule: choose the smallest mode that materially improves reliability.
- A "What it costs" section shows where the Foundation adds tokens, with blank and filled sizes measured on the worked example, the condition under which each practice is called for, how to keep the cost down, and what to count to estimate and measure it. The bootstrap prompt's audit report asks for those inputs and gives input and output tokens separately.
- The root README and every toolkit README say in plain words that the Foundation is provided as is, without warranty, that it is not professional advice, that users are responsible for how they and their agents use it, and that the license's limits of liability apply, with the license text governing. "Start here", the bootstrap prompt, and each toolkit README and complete edition link to it before their first section, and in the complete editions the license link points to the license text at the end of the file.
- The README states that 1.1 is under review and not yet released. The toolkit READMEs link to the worked example as released with version 1.1, not to the moving main branch.

### Licenses

- All four toolkit licenses now use the root's standard MIT text. The 1.0 licenses in Toolkits 03 and 04 were shortened and lacked the full warranty disclaimer.

### Complete editions

- Each toolkit's single-file complete edition includes the 1.1 additions above, its JSON schema, and the license. The Discord posts are left out, and each edition names the files it does not include. Each edition links to the risk notice in its opening lines, before anything the reader is told to do.
- The editions are generated by `scripts/build_release.py`.

### Repository

- Added `tests/`: regression tests for both Python tools, the four schemas and their examples, the task contract round trip, the example hook, the harness's event-log example, the worked example, the release build, and repository consistency. Run them with `python -m unittest discover -s tests`.
- Added `scripts/build_release.py`, which generates the complete editions and builds the release from the committed state: the four ZIPs, `SHA256SUMS.txt`, and `RELEASE_MANIFEST.json`. The ZIPs store files uncompressed, with fixed timestamps and attributes, so the same commit gives the same bytes on any machine. `python scripts/build_release.py verify` rebuilds the commit named in the manifest and compares every file.
- The command-line tools write UTF-8, so a character in a file name or a quoted line cannot stop a report, wherever its output goes.
- Changed from 1.0: each ZIP's top folder is now the numbered folder name, for example `01-agent-readiness-knowledge-elicitation-toolkit/`, so unzipping all four into one folder gives the same layout as a clone, and paths from one toolkit to another work from the ZIPs.

## 1.0 (2026-07-24)

- First release: four toolkits, the foundation index, and the bootstrap prompt.
