# Sample AI Workspace Structure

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
