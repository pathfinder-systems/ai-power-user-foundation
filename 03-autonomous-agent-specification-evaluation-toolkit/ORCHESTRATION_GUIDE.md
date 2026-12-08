# Orchestrating Several Agents

How one owner can run several AI agents on the same project without losing control of scope, evidence, or decisions.

This builds on the planner–worker model in `GUIDE.md` with a concrete loop that works across different tools and chats.

Use it when one owner directs two or more agents, or one agent across many sessions, on work where a wrong step is costly. For a single session making a small, reversible change, a task contract and a completion packet are enough.

## One agent or several

Start with one agent. Give it what each step needs as files: a step folder that lists what to read and write (Toolkit 02's staged pipeline and `STEP_CONTEXT_TEMPLATE.md`), and skills that load their detail only when a step calls for it. A second agent adds coordination, handoffs, and another place for context to go wrong, so add one only for something a single agent cannot give you:

- **Independent review.** The agent that did the work, or directed it, shares its assumptions. Reading a different folder does not change that. Promotion and high-risk work need a reviewer who did neither; see the review table below.
- **Separation for safety.** An agent that reads untrusted content should not also hold private data and a way to send things out. Splitting those across agents with different tools is a control; see the lethal trifecta in the handbook's `AGENT_THREAT_MODEL.md`.
- **Work that truly runs in parallel.** Independent pieces that touch different files and need no result from each other.

Sequential work with a person reviewing between steps rarely needs more than one agent.

## Roles

| Role | Owns | Does not |
|---|---|---|
| **Owner** | goals, decisions, approvals, and every privileged or live step | assemble tasks from chat history |
| **Orchestrator** | scoping, writing self-contained task orders, checking the implementer's work against the order, and routine coordination | call that check independent review: it directed the work, so it shares the order's assumptions |
| **Implementer** | implementation, regression tests, scoped validation, documentation updates, commit and push as ordered, and the return packet | continue past STOP or widen scope |
| **Architect** | consequential architecture, design, and planning decisions | receive whole transcripts; it gets one concrete decision with source-backed options |

Role labels are choices, not verified rankings of models. The owner picks which model fills each role and at what effort. Use medium effort for ordinary bounded work, and high effort for complex failures and for independent review.

## The loop

1. The orchestrator maps the real scope (see *Operating Conventions* in the AI-Assisted Systems Engineering Handbook) and writes one self-contained order to a file.
2. The orchestrator gives the owner **one** short forwarding instruction.
3. The owner forwards it to the implementer, usually in a new conversation.
4. The implementer works within scope, validates, commits and pushes as the order says, returns a packet, and stops.
5. The owner pastes the packet back to the orchestrator.
6. The orchestrator checks the work against its order: it reads the code, re-runs the tests, and checks commit IDs and evidence. Then it writes the next order.
7. Consequential design questions go to the architect as one concrete decision, with options and sources.
8. Before anything is promoted, a reviewer who neither wrote nor directed the work checks the result against the owner's original requirement and the evidence.

The owner never has to assemble a task from chat history or pick which earlier reply to forward.

## Two kinds of review

| Review | Who | Question | What it catches |
|---|---|---|---|
| Conformance | the orchestrator | Did the implementer do what the order said, with evidence? | skipped steps, unsupported claims, widened scope |
| Independent | someone who neither wrote nor directed the work, given the original requirement and the evidence | Is the result right, and was the order right? | a mistake in the order itself, which a faithful implementation reproduces |

A conformance check cannot catch a wrong order. Example: the owner asks for items published after the 10th, and the order says after the 1st. The implementer follows the order, the tests written from the order pass, and the orchestrator's check passes. Only a reviewer reading the owner's original requirement sees the mismatch. That reviewer reports it, and the owner decides which date is right before anything is promoted.

Use a conformance check for routine, reversible steps. Require independent review before promotion, and for high-risk or irreversible work. In the packet, name which kind of review happened.

Give the independent reviewer a fresh context: the owner's original requirement, the evidence, and the files, not the conversation that produced the work. A reviewer that has read the reasoning tends to accept it. Where you can, use a different model, or a model from a different provider, from the one that did the work: models that share training and defaults share blind spots, and a second look from the same model is more likely to miss the same thing. Ask the reviewer to try to break the result, not to confirm it, and to say what it did not check.

## Order rules

- **Self-contained.** The implementer and architect have no memory of the orchestrator's chat. Open every order with a session context block: the roles; the git facts (repository, worktree, branch, base commit, and what may and may not be edited); standing permissions; the current program state; inputs and evidence paths; and the owner's decisions with dates. Write it so it can start a brand-new conversation.
- **One live order per file.** Archive the previous order before overwriting it. A second concurrent order goes in its own file.
- **Gate on exact git facts.** Write `HEAD = origin/<branch> = <commit>`, not "after the last change was pushed". Session notes are often written before their own push.
- **Shared history only grows.** Ledgers are append-only. A shared handoff card keeps one current entry per workstream; superseded entries move to the ledger, never into the bin. Never replace or shorten another workstream's entry (Toolkit 02's `SESSION_MEMORY_PROTOCOL.md`).
- **Explicit end.** Every order ends with the packet type to return, the commit and push instructions, and STOP.

Use `templates/TASK_ORDER_TEMPLATE.md`. Before sending a filled order, check it with the handbook's checker in complete mode, which fails on missing or empty sections and undecided choices:

```text
python ../04-ai-assisted-systems-engineering-handbook/tools/template_check.py my_order.md --template templates/TASK_ORDER_TEMPLATE.md --complete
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
