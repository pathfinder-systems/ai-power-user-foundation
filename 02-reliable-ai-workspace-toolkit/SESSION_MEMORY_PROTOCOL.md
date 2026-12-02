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
| `ledger.md` | dated decisions, file ownership, cross-session handoff notes | append only |
| `task_history/` | archived task orders | add one per meaningful order |
| `task_history/index.jsonl` | one row per archived order: goal, stage, branch, remote, working-tree state | append only |
| `docs_index.jsonl` | curated pointers to documents future sessions should open | review monthly; remove stale pointers |
| `search/` | generated retrieval index | rebuild; replace atomically |
| `sessions/` | optional heartbeat files when several sessions run at once | one per session |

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
- **Shared by several agents or workstreams:** entries only grow. Add the new entry at the top or bottom and never truncate, because other workstreams depend on what is already there.

Different documents describing different write styles for the same file is a common contradiction. Pick one per file and write it down.

## Concurrent sessions

When more than one session may edit the workspace:

- each session writes or updates a heartbeat file under `sessions/`;
- active file ownership goes in the ledger;
- a session checks ownership before editing and leaves files in another session's active workstream alone.

## Indexes are pointers, not authority

`docs_index.jsonl` and the generated search index help find documents. Neither overrides the source-authority registry, verified artifacts, code, contracts, or owner documents.

## Never store

- secrets, keys, tokens, or credentials;
- private account data;
- full chat transcripts.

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
