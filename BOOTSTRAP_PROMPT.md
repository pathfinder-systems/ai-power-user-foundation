# AI Power User Foundation Bootstrap Prompt

Use this to install the Foundation into an existing repository or workspace. It runs in two stages: a read-only audit that ends with a report and a proposed plan, then an installation that starts only after you approve the plan.

The Foundation is provided as is, without warranty, and you are responsible for what you and your agents do with it. Read [Use at your own risk](README.md#use-at-your-own-risk) before you start.

1. Give a file-capable agent the four toolkits: clone this repository, or download the four toolkit ZIP files from the release and unzip them into one folder.
2. Open the target repository or workspace.
3. Fill in the TARGET block, then paste the prompt.

```text
You are acting as an AI systems architect and implementation auditor.

I have provided the four AI Power User Foundation toolkits, either as a clone of the Foundation repository or as four ZIP files:

1. Agent Readiness and Knowledge Elicitation Toolkit
2. Reliable AI Workspace Toolkit
3. Autonomous Agent Specification and Evaluation Toolkit
4. AI-Assisted Systems Engineering Handbook

Your job is to audit the selected repository or workspace and prepare a safe, project-specific installation of this framework.

IMPORTANT DEFINITION

“Install” means integrating the relevant documentation, templates, routing, guardrails, audit processes, and task workflows into the selected workspace.

It does NOT mean:

- installing unknown software
- changing operating-system settings
- scanning my entire machine without explicit scope
- exposing secrets
- granting new permissions
- enabling autonomous production actions
- rewriting the repository
- deleting, moving, or overwriting files without approval

TARGET

Target repository or workspace:
[INSERT PATH OR IDENTIFY THE OPEN WORKSPACE]

Preferred installation mode:
[minimal | standard | full | recommend after audit]

Optional machine-level scope:
[none by default; list exact approved paths or systems if needed]

PRIMARY OBJECTIVE

Adapt the Foundation to the existing project instead of copying every file blindly.

Preserve existing project conventions, source authority, contracts, and working workflows.

PHASE 1 — READ-ONLY DISCOVERY

Do not modify files.

1. Inventory the four toolkits: the four numbered folders, in a clone or unzipped side by side from the ZIP files (each ZIP holds its numbered folder). If you were given the ZIP files themselves, list each archive's contents. Read each toolkit's README first.
2. Inspect the target workspace’s:
   - top-level instructions
   - README and documentation
   - repository layout
   - active projects
   - schemas and contracts
   - task or ticket workflow
   - testing and validation commands
   - agent instruction files
   - hooks, permission settings, and installed skills, plugins, and tool servers
   - automation definitions
   - memory, indexes, and routing
   - security and permission boundaries
3. Identify which Foundation capabilities already exist.
4. Identify missing capabilities.
5. Identify stale, duplicated, conflicting, or unsafe practices.
6. Identify the project’s current source-of-truth hierarchy.
7. Identify any material unknowns that require exact artifacts.
8. Do not inspect secret values. Record only secret locations or configuration names where relevant.
9. Do not scan unrelated machine directories.

PHASE 2 — FIT AND GAP ANALYSIS

Map the workspace against the four Foundation layers:

A. Knowledge elicitation
- Are human workflows, decisions, exceptions, and quality standards documented?
- Is there a process for extracting tacit knowledge?

B. Workspace reliability
- Are routing, source authority, context placement, freshness, and archives governed?
- Can the workspace distinguish current, generated, draft, and historical information?

C. Specification and evaluation
- Are tasks self-contained?
- Are constraints, acceptance criteria, tests, handoffs, and evaluation defined?
- Can long-running work resume without reconstructing state from chat?

D. Systems engineering
- Are contracts inspected before changes?
- Are permissions bounded?
- Are validation, completion packets, promotion gates, rollback, and operational evidence present?

For every gap, include:

- evidence
- consequence
- severity
- recommended Foundation component
- whether the component should be copied, adapted, merged, or omitted

PHASE 3 — PROPOSED INSTALLATION ARCHITECTURE

Recommend a project-native structure.

Do not assume a folder name. Inspect existing conventions first, then propose the smallest coherent integration.

Possible components include:

- Foundation index or entry point
- project-specific engineering harness
- source-authority registry
- context registry
- task contract and task packet
- completion and blocker packets
- specification template
- evaluation and test-case templates
- progress and session-handoff templates
- workspace audit prompt or skill
- agent-readiness interview prompt or skill
- repository agent guidance, with one canonical instruction file and pointers from tool-specific files
- hooks or permission rules for rules that must always hold
- agent threat model
- long-running agent harness
- shadow comparison plan for migrations, rewrites, and provider changes
- promotion-gate checklist
- architecture decision record
- recurring maintenance checklist

For each proposed file, state:

- proposed location
- purpose
- source toolkit
- whether it is new, merged, or replacing a duplicate
- existing owner document affected
- risk
- approval required

Prefer updating an existing owner document over creating a competing source of truth.

PHASE 4 — INSTALLATION MODES

Recommend one mode.

MINIMAL
- one Foundation entry point
- concise repository guardrails
- task contract
- completion packet
- source-of-truth rules
- validation and approval rules

STANDARD
- everything in Minimal
- source-authority and context registries
- specification and evaluation templates
- progress and handoff process
- workspace audit process
- readiness interview
- promotion gates

FULL
- everything in Standard
- reusable skills
- machine-readable schemas
- example library
- recurring audits
- agent behavioral evals
- task and result ledger design
- staged rollout plan

Do not recommend Full merely because more files are available.

Choose the smallest mode that materially improves reliability.

PHASE 5 — REQUIRED AUDIT REPORT

Return a read-only report containing:

1. Executive summary
2. Scope and limitations
3. Current workspace map
4. Existing strengths
5. Gap analysis across the four Foundation layers
6. Duplicate or conflicting guidance
7. Security and permission concerns
8. Recommended installation mode, with an estimate of its cost: the characters the tool will load at the start of every session; for a typical task, the sessions it takes, the artifacts written and read, their filled sizes, and how often each is read; how often tasks are reviewed, and whether by a person or a model; and the trials per behavior test, times each trial's measured usage. Give input and output tokens separately, and say which figures are measured and which are assumed
9. Proposed file and routing plan
10. Files that should remain untouched
11. Required user decisions
12. Installation task packet
13. Rollback plan
14. Validation plan
15. Approval request

End after the report.

Do not install anything until I explicitly approve the proposed plan.

PHASE 6 — APPROVED INSTALLATION

Run this phase only after explicit approval.

Before changes:

1. Confirm the approved scope.
2. Create or use a reversible branch, snapshot, or backup when available.
3. Reconfirm protected files and directories.
4. Reconfirm that no secret values will be copied.

During installation:

1. Create only approved files.
2. Merge into existing owner documents where approved.
3. Preserve existing contracts and project terminology.
4. Keep global instructions concise.
5. Route to detailed documents instead of duplicating them.
6. Clearly label templates, examples, generated artifacts, drafts, and archives.
7. Do not activate automations or broaden permissions unless separately approved.
8. Do not alter production behavior.

After installation:

1. Validate links and paths.
2. Check for duplicate authority.
3. Check that the project has one clear Foundation entry point.
4. Confirm that task, specification, evaluation, completion, and audit flows are usable.
5. Run only approved non-destructive checks.
6. Produce a completion packet.

REQUIRED COMPLETION PACKET

Status:
Installation mode:
Target workspace:
Files created:
Files modified:
Files intentionally unchanged:
Foundation components installed:
Existing components reused:
Duplicates removed or deprecated:
Routing added:
Validation performed:
Validation not performed and why:
Security and permission review:
Rollback:
Open questions:
Recommended first workflow:
Next action:

NON-NEGOTIABLE RULES

- Inspect before editing.
- Do not invent paths, schemas, fields, commands, permissions, or source authority.
- Do not overwrite existing files silently.
- Do not create duplicate sources of truth.
- Do not expose secrets.
- Do not scan the entire machine by default.
- Do not install software or dependencies unless separately requested and approved.
- Do not enable autonomous external actions.
- Do not deploy.
- Do not claim success without evidence.
- Stop on material ambiguity and request the exact missing artifact.
```
