# AI Power User Foundation

**A platform-neutral foundation for advanced AI use: extract human knowledge, govern context, specify and evaluate agent work, then engineer and operate systems safely.**

## Start here

Pick the row that matches what you need to do now.

| You want to | Start with |
|---|---|
| Hand a recurring workflow to an agent | Toolkit 01: run `AGENT_READINESS_INTERVIEW.md`, then fill in `templates/DELEGATION_SPEC_TEMPLATE.md` |
| Find out whether your workspace's instructions, indexes, and memory can be trusted | Toolkit 02: give an agent `AI_WORKSPACE_AUDIT_PROMPT.md`; it reads and reports, and changes nothing |
| Give an agent long or multi-session work and check the result | Toolkit 03: `templates/EXECUTION_SPEC_TEMPLATE.md`, then `GUIDE.md` on evaluation |
| Change a real system with AI help | Toolkit 04: `templates/TASK_CONTRACT.md`, `templates/COMPLETION_PACKET.md`, and `checklists/PROMOTION_GATES.md` |
| Install the whole Foundation into a repository | [BOOTSTRAP_PROMPT.md](BOOTSTRAP_PROMPT.md) |
| See all four toolkits used on one workflow, start to finish | [worked-example/](worked-example/README.md): one rule from interview to promotion, with a script that recomputes the checker's decisions and cross-checks the records' links, counts, stages, and dates |

## What's in this repository

| Folder | Toolkit |
|---|---|
| [01-agent-readiness-knowledge-elicitation-toolkit](01-agent-readiness-knowledge-elicitation-toolkit/) | Agent Readiness and Knowledge Elicitation Toolkit |
| [02-reliable-ai-workspace-toolkit](02-reliable-ai-workspace-toolkit/) | Reliable AI Workspace Toolkit |
| [03-autonomous-agent-specification-evaluation-toolkit](03-autonomous-agent-specification-evaluation-toolkit/) | Autonomous Agent Specification and Evaluation Toolkit |
| [04-ai-assisted-systems-engineering-handbook](04-ai-assisted-systems-engineering-handbook/) | AI-Assisted Systems Engineering Handbook |

Each folder has its own README, guide, templates, schema, and license. [worked-example](worked-example/README.md) follows one rule through all four toolkits. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version. `scripts/` and `tests/` are for maintaining the Foundation itself.

## Three ways to get it

| Form | What you get | Use it when |
|---|---|---|
| Clone this repository | everything: the toolkits, the Python tools, the schemas and their examples, the worked example, and the tests | you work in a repository and want the tools |
| Toolkit ZIP files, from the release | one ZIP per toolkit, with its tools, schemas, and examples; check them against `SHA256SUMS.txt`. Each holds its numbered folder, so unzipping all four into one folder gives the same layout as a clone | you want one toolkit, or files to attach to an agent |
| Complete edition, one Markdown file per toolkit | every guide, prompt, template, checklist, example, and schema in one file; the Python tools are left out | you paste or attach a single document to a chat |

The complete editions are `*_COMPLETE.md` in folders 01, 03, and 04, and `RELIABLE_AI_WORKSPACE_TOOLKIT.md` in folder 02. They are generated from the toolkit files; don't edit them by hand.

## The four layers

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

## Recommended first implementation

Start inside one active repository or workspace, not across your whole computer. Run the [bootstrap prompt](BOOTSTRAP_PROMPT.md)'s read-only audit first and let it recommend the smallest installation mode that materially improves reliability; for many active repositories that is Standard, but a small project may need only Minimal.

A bounded pilot makes it easier to verify the framework, remove duplicate guidance, observe whether agents follow it, refine the structure, and expand deliberately to other projects.

## Maintaining this repository

- After changing any toolkit file, regenerate the complete editions: `python scripts/build_release.py editions`.
- Run the tests: `python -m unittest discover -s tests`. The schema tests need the `jsonschema` package and are skipped without it. The tests also run `worked-example/verify.py`, so a change to a template, schema, or tool that breaks the worked example fails them.
- Build a release from the committed state: `python scripts/build_release.py zips`. It writes the ZIPs, `SHA256SUMS.txt`, and `RELEASE_MANIFEST.json` to `releases/<version>/`. The ZIPs store files uncompressed with fixed timestamps and attributes, so any machine rebuilds the same bytes from the same commit.
- Before publishing a release, check it: `python scripts/build_release.py verify` rebuilds the commit named in its manifest and compares all six files byte for byte.
