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

### Multiple repositories

Use a top-level registry:

```text
external-projects/
└── REGISTRY.md
```

The registry can document repository location, purpose, authority, access method, and current status without copying each repository into the main workspace.
