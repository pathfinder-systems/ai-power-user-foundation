# Orchestrating Several Agents

How one owner can run several AI agents on the same project without losing control of scope, evidence, or decisions.

This builds on the planner–worker model in `GUIDE.md` with a concrete loop that works across different tools and chats.

## Roles

| Role | Owns | Does not |
|---|---|---|
| **Owner** | goals, decisions, approvals, and every privileged or live step | assemble tasks from chat history |
| **Orchestrator** | scoping, writing self-contained task orders, independent review of the implementer's work, and routine coordination | count its own implementation as independent review |
| **Implementer** | implementation, regression tests, scoped validation, documentation updates, commit and push as ordered, and the return packet | continue past STOP or widen scope |
| **Architect** | consequential architecture, design, and planning decisions | receive whole transcripts; it gets one concrete decision with source-backed options |

Role labels are choices, not verified rankings of models. The owner picks which model fills each role and at what effort. Use medium effort for ordinary bounded work, and high effort for complex failures and for independent review.

## The loop

1. The orchestrator maps the real scope (see *Operating Conventions* in the AI-Assisted Systems Engineering Handbook) and writes one self-contained order to a file.
2. The orchestrator gives the owner **one** short forwarding instruction.
3. The owner forwards it to the implementer, usually in a new conversation.
4. The implementer works within scope, validates, commits and pushes as the order says, returns a packet, and stops.
5. The owner pastes the packet back to the orchestrator.
6. The orchestrator reviews independently: it reads the code, re-runs the tests, and checks commit IDs and evidence. Then it writes the next order.
7. Consequential design questions go to the architect as one concrete decision, with options and sources.

The owner never has to assemble a task from chat history or pick which earlier reply to forward.

## Order rules

- **Self-contained.** The implementer and architect have no memory of the orchestrator's chat. Open every order with a session context block: the roles; the git facts (repository, worktree, branch, base commit, and what may and may not be edited); standing permissions; the current program state; inputs and evidence paths; and the owner's decisions with dates. Write it so it can start a brand-new conversation.
- **One live order per file.** Archive the previous order before overwriting it. A second concurrent order goes in its own file.
- **Gate on exact git facts.** Write `HEAD = origin/<branch> = <commit>`, not "after the last change was pushed". Session notes are often written before their own push.
- **Shared logs only grow.** In shared handoff files and ledgers, add new entries and keep the history. Never replace or truncate them.
- **Explicit end.** Every order ends with the packet type to return, the commit and push instructions, and STOP.

Use `templates/TASK_ORDER_TEMPLATE.md`. To check a filled order for missing sections, run the handbook's checker:

```text
python ../04-ai-assisted-systems-engineering-handbook/tools/template_check.py my_order.md --template templates/TASK_ORDER_TEMPLATE.md
```

## The forward block

What the orchestrator hands the owner:

````text
**<Order title>**
<One line on what this order does.>
Forward to: <model, effort>

```
Read <absolute path to the order file> and follow the instructions.
```
````

## One contract per channel

| Channel | Contract |
|---|---|
| Handoff from a person to an agent | a prose task order (the template above) |
| Structured gateway or queue | a JSON task contract (see the handbook's task-contract schema) |
| Experiments and pre-registration | frozen configuration files |
| Long-running, high-risk, or multi-phase work | the execution specification |

When converting between formats, keep the objective, allowed and prohibited scope, source authority, risk and approvals, validation and acceptance criteria, and the stop, recovery, and return requirements. Never infer missing paths, permissions, schemas, or authority just to satisfy another format.

## Working with an owner who doesn't code

- Use plain language and keep it short. Explain decisions by their effect, their risk, and what the owner must do.
- When several workstreams share one chat, label each update by track, for example `[Main]` or `[Docs]`.
- Give one command per code block, written for the shell where it runs, with absolute paths and no placeholders.
- The owner runs every elevated step and types their own passwords and keys. Give time-limited commands only when the owner is at the terminal.
- Never hand the owner a diff to apply. Run the validation yourself.
- Ask only for decisions that are the owner's, and lead with a recommendation.

## What needs the owner's specific authorization

- automated messages, new chats, or scheduling;
- external comments, pull request operations, or merges;
- any change to live systems.

An approval covers one action. It does not carry over to the next.

## Ceremony versus walls

Different agents can run with different amounts of ceremony: a full packet for every step in one tool, one packet per task in another. The hard walls (secrets handling, live-system approvals, evidence first, documentation discipline) are the same for every agent and never get lighter.
