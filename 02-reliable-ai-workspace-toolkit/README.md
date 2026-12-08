# Reliable AI Workspace Toolkit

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

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [LICENSE.md](LICENSE.md).
