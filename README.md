# AI Power User Foundation

## Channel topic

**A platform-neutral foundation for advanced AI use: extract human knowledge, govern context, specify and evaluate agent work, then engineer and operate systems safely. Start with the pinned index and use the four toolkits in order.**

## What's in this repository

| Folder | Toolkit |
|---|---|
| [01-agent-readiness-knowledge-elicitation-toolkit](01-agent-readiness-knowledge-elicitation-toolkit/) | Agent Readiness and Knowledge Elicitation Toolkit |
| [02-reliable-ai-workspace-toolkit](02-reliable-ai-workspace-toolkit/) | Reliable AI Workspace Toolkit |
| [03-autonomous-agent-specification-evaluation-toolkit](03-autonomous-agent-specification-evaluation-toolkit/) | Autonomous Agent Specification and Evaluation Toolkit |
| [04-ai-assisted-systems-engineering-handbook](04-ai-assisted-systems-engineering-handbook/) | AI-Assisted Systems Engineering Handbook |

Each folder has its own README, guide, templates, schemas and license. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

---

## Pinned foundation index

# AI Power User Foundation

These four resources form one practical progression for using AI as a serious operating system rather than a collection of isolated prompts.

### 01 — Extract the Knowledge

**Agent Readiness and Knowledge Elicitation Toolkit**

Use this to uncover recurring workflows, tacit judgment, decision rules, exceptions, quality standards, escalation boundaries, and automation candidates.

**Core question:** What does the human know and do that the agent must understand?

### 02 — Build the Workspace

**Reliable AI Workspace Toolkit**

Use this to organize and govern durable and situational context, source authority, routing, freshness, memory, archives, conflicts, and workspace audits.

**Core question:** How should knowledge be stored, found, trusted, and maintained?

### 03 — Specify and Evaluate the Work

**Autonomous Agent Specification and Evaluation Toolkit**

Use this to define self-contained problems, deliverables, constraints, decomposition, acceptance criteria, test cases, progress continuity, and independent evaluation.

**Core question:** How can an agent execute the work and prove that it succeeded?

### 04 — Engineer and Operate the System

**AI-Assisted Systems Engineering Handbook**

Use this to implement verified contracts, bounded engineering tasks, modular architecture, schema and data safety, reliability, least-privilege tools, promotion gates, and operational evidence.

**Core question:** How can implementation be integrated, validated, promoted, and operated safely?

## Full progression

```text
human expertise
→ structured knowledge
→ governed context
→ executable specification
→ bounded implementation
→ independent evaluation
→ trusted operation
→ feedback and refinement
```

The resources are designed as **durable infrastructure**: platform-neutral principles, templates, and systems that remain useful beyond individual models, vendors, interfaces, or product cycles.

---

# AI Power User Foundation Bootstrap Prompt

Give a file-capable agent the four toolkits (clone this repository, or attach the four toolkit ZIP files), open the target repository or workspace, and paste the prompt below.

```text
You are acting as an AI systems architect and implementation auditor.

I have attached four AI Power User Foundation resource packages:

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

1. Inspect the attached ZIP packages and inventory their contents.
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
8. Recommended installation mode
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

---

## Recommended first implementation

For most users, begin with **Standard mode** inside one active repository or workspace.

Do not begin by auditing the entire computer.

A bounded repository pilot makes it easier to verify the framework, remove duplicate guidance, observe whether agents follow it, refine the structure, and expand deliberately to other projects.
