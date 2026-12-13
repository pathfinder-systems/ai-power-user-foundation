# Autonomous Agent Specification and Evaluation Toolkit — Complete Edition

> Platform-neutral toolkit for reliable long-running agent work.

> Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

> Single-file reading edition of version 1.1, generated from the toolkit's files. It holds every guide, prompt, template, checklist, example, and schema. The schema's valid and invalid examples (`schemas/examples/`) are separate files. Get them from the repository or the toolkit ZIP. The license is at the end.

---

# Overview

A platform-neutral toolkit for converting a defined workflow into an execution-ready specification that autonomous or semi-autonomous agents can follow, verify, pause, resume, and complete safely.

It is designed for coding agents, research agents, content agents, planner–worker systems, long-running automations, and multi-session projects.

Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

## What it solves

A good prompt may be enough for a short interaction. It is usually not enough for work that runs for hours, spans sessions, involves several agents, must survive interruption, or requires independent verification.

This toolkit turns intent and context into executable work through five interacting layers:

1. **Intent** — desired outcome, priorities, and trade-offs
2. **Context** — relevant facts, tools, sources, and constraints
3. **Specification** — executable description of the work
4. **Execution** — bounded action with preserved state
5. **Evaluation** — evidence that the result is correct

## Included

- complete guide
- orchestration guide for running several agents with one owner
- task order template for self-contained handoffs between agents
- long-running agent harness for work that spans many sessions
- agent behavior tests: tasks, graders, trials, and regression suites
- related tools and methods: spec-driven tools, open standards, and further reading
- specification builder and review prompts
- reusable specification-engineer skill
- execution, constraint, decomposition, acceptance, evaluation, progress, handoff, and planner–worker templates
- research, content, and software examples
- JSON execution-spec schema, with a valid and an invalid example in `schemas/examples/`
- checklist, Discord post, and MIT license

## Safety posture

- identify source authority
- use least privilege
- require approval for irreversible or high-impact actions
- preserve progress and evidence
- never rely only on agent self-report for completion

## Worked example

The Foundation repository's [worked example](https://github.com/pathfinder-systems/ai-power-user-foundation/tree/v1.1/worked-example) follows one rule through all four toolkits. This toolkit covers step 4: the execution spec (`3-execution-spec.json`), a test suite written from the rules rather than from any order (`3-test-cases.md`, with T-3 in the full template), and the trial records in the results format of `AGENT_BEHAVIOR_TESTS.md` (`evidence/trials.json`). The next handoff is Toolkit 04's task contracts. The example is in the repository only, not in the ZIP files or the complete editions; the link opens it as released with version 1.1.

## Use at your own risk

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [License](#license), at the end of this file.

---

# Guide

## 1. Why specifications matter

In short conversations, a human can notice drift, clarify missing context, reject weak output, and stop dangerous actions. Long-running agents cannot depend on continuous correction. That oversight must be encoded before execution through goals, constraints, acceptance criteria, checkpoints, state preservation, evaluation, and escalation.

A specification is not merely a longer prompt. It is an execution contract.

## 2. The five-layer model

### Intent
Defines desired outcomes, priorities, trade-offs, success hierarchy, and unacceptable outcomes.

### Context
Supplies facts, schemas, tools, project state, historical decisions, and source authority.

### Specification
Translates intent and context into deliverables, constraints, decomposition, completion criteria, evaluation, and recovery behavior.

### Execution
Covers planning, task assignment, tool use, progress preservation, handoffs, retries, and exceptions.

### Evaluation
Provides test cases, measurable checks, independent review, regression detection, and outcome verification.

## 3. Self-contained problem statements

A capable but unfamiliar operator should be able to begin without inventing critical assumptions. Define background, current state, problem, desired outcome, users, sources, exclusions, deliverables, risks, and unresolved questions.

Self-contained does not mean copying the whole workspace. Include critical facts directly and route to exact authoritative sources.

## 4. Acceptance criteria

Acceptance criteria must be observable and independently understandable.

- **Structural:** required files, fields, formats, and naming
- **Functional:** expected behavior and state transitions
- **Quality:** accuracy, clarity, completeness, and edge-case handling
- **Safety:** prohibited changes remain absent and approvals are present
- **Continuity:** progress logs and handoffs allow safe resumption

## 5. Constraint architecture

Use four categories:

- **Must:** required actions or conditions
- **Must not:** prohibited actions or outcomes
- **Prefer:** trade-offs among valid approaches
- **Escalate:** conditions the agent must not resolve alone

Every constraint should prevent a realistic failure. Remove low-signal rules.

## 6. Decomposition

Break large work into components that are independently executable, testable, and recoverable. Each task should define its purpose, inputs, output, dependencies, permissions, verification, and completion evidence.

For dynamic projects, define decomposition rules rather than every task in advance: maximum task size, dependency ordering, checkpoints, validation before integration, and replanning conditions.

## 7. Planner–worker systems

- **Planner:** interprets the spec, builds a task graph, assigns risk, and maintains global state.
- **Worker:** executes only the assigned scope and preserves evidence.
- **Verifier:** checks output against acceptance criteria and accepts, rejects, or requests correction.

These can be separate agents or separate phases, but the responsibilities should remain distinct.

## 8. Progress continuity

Long-running work must survive context limits, model changes, interruptions, and handoffs. Maintain a progress log containing current objective, completed and active tasks, evidence, decisions, failures, blockers, modified files, tests, and the next action.

The next executor should never need to reconstruct state from scattered chat history.

For work that spans many sessions, see `LONG_RUNNING_AGENT_HARNESS.md`: a feature list with pass flags, a progress file, a start script, and a fixed routine for each session.

## 9. Evaluation design

Design evaluation before execution.

- **Deterministic checks:** schemas, tests, calculations, files, links, hashes, status
- **Rubric checks:** clarity, usefulness, coherence, relevance
- **Independent review:** separate agent, human sample, external system
- **Outcome evaluation:** intended downstream effect occurred

Use normal, boundary, missing-data, conflicting-source, adversarial, and regression test cases.

To test the agent's behavior itself, such as whether it follows the instructions, keeps scope, and stops when it should, see `AGENT_BEHAVIOR_TESTS.md`.

## 10. Session handoffs

A handoff should include the spec reference and version, current objective, completed and pending work, blockers, decisions, evidence, changed files, tests, next action, and prohibited assumptions. The receiver should validate the handoff before continuing.

## 11. Failure and recovery

Define behavior for missing inputs, source conflict, tool failure, rate limits, failed tests, partial completion, duplicate runs, timeouts, permission denial, and corrupted state. Specify retry limits, fallback, rollback, notification, and resume point.

## 12. Specification review

Before execution, review for unclear outcomes, missing authority, conflicting constraints, oversized tasks, untestable acceptance criteria, excessive permissions, weak continuity, unsafe autonomy, and evaluation gaps.

## 13. Deployment stages

1. Specification rehearsal
2. Dry run
3. Limited execution
4. Supervised project
5. Bounded autonomy
6. Expanded autonomy

Expand only after evidence, regression tests, and monitoring.

As evidence grows, people move outward: from approving each step, to reviewing changes at a fixed review point, to writing the rules and checks that agents work within. People keep the important judgment calls. Toolkit 04's `VERIFICATION_FIRST_ENGINEERING.md` describes this in a large migration.

## 14. Minimum viable execution specification

A controlled pilot requires:

- purpose and observable outcome
- current state and authoritative sources
- deliverables
- must, must-not, prefer, and escalate constraints
- task-boundary rules
- acceptance criteria
- evaluation plan
- progress tracking and handoffs
- permissions and stop conditions
- failure recovery
- independent completion evidence

---

# Orchestration Guide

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

---

# Long-Running Agent Harness

Some work is larger than one context window. It takes many sessions, and each session starts with no memory of the last. This harness makes each fresh session productive and keeps the work honest across all of them.

It generalizes the pattern Anthropic described in "Effective harnesses for long-running agents" (November 2025).

## 1. Two kinds of session

- **Initializer, once.** Turns the specification into a working environment: a feature list with every item failing, a progress file, a start script, and a first commit.
- **Working session, repeated.** Picks one item, builds it, verifies it end to end, records progress, commits, and leaves the repository clean.

The initializer can be a separate prompt or a separate agent. What matters is that the setup is done once, deliberately, before any feature work.

## 2. Files

| File | Holds | Who changes it |
|---|---|---|
| Feature list (JSON) | every required behavior, with verification steps and a pass flag | the initializer writes it; working sessions change only `passes` and `evidence` |
| Progress file | what each session did, what is next, open problems | each working session appends |
| Start script | installs, starts the system, and runs a smoke test | the initializer; updated when setup changes |
| Version-control history | what changed, and the way back | every session commits |

Why JSON for the feature list: the post reports that models are less likely to change or overwrite a JSON file inappropriately than a Markdown file. A structured file also lets a script count what passes and check that nothing else changed.

```json
[
  {
    "id": "F-014",
    "category": "functional",
    "description": "A signed-in user can rename a saved report",
    "steps": [
      "Open a saved report",
      "Choose Rename and enter a new name",
      "Reload the page and confirm the new name is shown"
    ],
    "passes": false,
    "evidence": null
  }
]
```

Write each item so a person could check it by following the steps. A vague item stays vague no matter how long the list is.

## 3. Working-session routine

**Start**

1. Confirm the location: working folder and branch.
2. Read the progress file and the recent commit history.
3. Read the feature list and pick the highest-priority failing item.
4. Run the start script and a basic end-to-end check before changing anything. If the check fails, fix that first. Don't build on a broken base.

**Work**

5. Work on one item.
6. Verify it the way a user would: through the real interface, using browser automation for a web app. The post found that unit tests and direct API calls alone missed failures that end-to-end checks caught.

**Finish**

7. Set `passes` to true only after that verification, and record the evidence.
8. Append to the progress file: what changed, the evidence, what's next, and open problems.
9. Commit the code, the feature list, and the progress file together, with a descriptive message. Writing the note first means a fresh checkout of the latest commit always has the latest handoff.
10. Leave the repository clean: no half-finished edits, and the build passing.

To test the routine, start a new session from a fresh checkout with no chat history. It should find the next item and the open problems from the repository alone.

## 4. Failure modes and fixes

The first five rows come from the post. The last two are additions from this toolkit.

| Failure | Fix |
|---|---|
| Tries to build everything at once | one item per session |
| Declares the project done early | the feature list is the definition of done; read it every session |
| Marks items done without testing | set the pass flag only after end-to-end verification |
| Leaves bugs or undocumented work for the next session | smoke test at the start; commit and progress note at the end |
| Spends time working out how to run the system | start script |
| Edits or deletes tests to make them pass | forbid it in the instructions (the post's prompt calls it unacceptable) and enforce it with a hook or CI check that fails when a working session changes test files |
| Runs out of context in the middle of an item | commit in small steps; write the progress note before compaction |

## 5. Keep evaluation independent

The session that sets `passes` is grading its own work. That is useful but not independent. Have a separate verifier re-run a sample of passed items, and all high-risk items, from a clean checkout. This is the planner, worker, and verifier split from the guide.

## 6. Resume from one event log

A progress note records what a session believed had happened, and it can be wrong. A session can stop after sending a message and before writing the note. A note can still say "waiting for approval" after the approval arrived. When steps have side effects or need approval, keep one append-only event log and derive the current state from it. Nothing else holds state: the progress file and any status report are views of the log, and when they disagree, the log wins.

- Append `step_started` before a step's action, and `step_done` once its effect is confirmed. A step that started and never finished may or may not have taken effect, so check before retrying it.
- The plan marks each step that needs approval. An approval covers the exact parameters in its request. If they change, request approval again.
- Never edit or delete an event. A correction is a new event.

The log of a task whose session stopped after event 6, `events.jsonl`:

```jsonl
{"seq": 1, "type": "task_started", "task": "T-7", "steps": [{"id": "collect"}, {"id": "draft"}, {"id": "send", "approval": true}]}
{"seq": 2, "type": "step_started", "step": "collect"}
{"seq": 3, "type": "step_done", "step": "collect", "evidence": "runs/T-7/items.json"}
{"seq": 4, "type": "step_started", "step": "draft"}
{"seq": 5, "type": "step_done", "step": "draft", "evidence": "drafts/T-7.md"}
{"seq": 6, "type": "approval_requested", "step": "send", "id": "A-12", "params": {"to": "team list", "body": "drafts/T-7.md"}}
```

A new session derives where the task stands from the log alone:

```python
import json

def resume(lines):
    """Return (next step, status), derived from the event log alone."""
    events = [json.loads(line) for line in lines if line.strip()]
    plan = events[0]["steps"]
    done, started, requests, answers = set(), set(), {}, {}
    for event in events:
        kind = event["type"]
        if kind == "step_started":
            started.add(event["step"])
        elif kind == "step_done":
            done.add(event["step"])
        elif kind == "approval_requested":
            requests[event["step"]] = event["id"]
        elif kind in ("approval_given", "approval_denied"):
            answers[event["id"]] = kind
    for step in plan:
        name = step["id"]
        if name in done:
            continue
        if name in started:
            return name, "started but not recorded done: check whether it took effect before retrying"
        if step.get("approval"):
            request = requests.get(name)
            if request is None:
                return name, "request approval"
            if request not in answers:
                return name, f"waiting for approval {request}"
            if answers[request] == "approval_denied":
                return name, f"stopped: approval {request} denied"
        return name, "ready"
    return None, "finished"
```

Each row adds its events to the log above and the rows before it:

| Events appended | `resume` returns |
|---|---|
| none: the session stopped after event 6 | `("send", "waiting for approval A-12")` |
| `{"seq": 7, "type": "approval_given", "id": "A-12", "by": "owner"}` | `("send", "ready")` |
| `{"seq": 8, "type": "step_started", "step": "send"}` | `("send", "started but not recorded done: check whether it took effect before retrying")` |
| `{"seq": 9, "type": "step_done", "step": "send", "evidence": "outbox/T-7.sent"}` | `(None, "finished")` |

To test resumption, stop a session at each of these points and start a new one with only the log. It should report the same step and status.

## 7. Limits

- Verification tools have blind spots. The post notes that its browser automation could not see browser-native alert dialogs. List what your checks cannot see and cover it another way.
- Unattended runs over many sessions still need the specification's stop conditions, approvals, and permission limits.
- Budget sessions and cost. Stop and report when the failing count stops falling.

## 8. How it maps to this toolkit

| Harness piece | Toolkit template |
|---|---|
| Feature list | `templates/ACCEPTANCE_CRITERIA_TEMPLATE.md`, in executable form |
| Progress file | `templates/PROGRESS_LOG_TEMPLATE.md`, in a lighter form |
| Session start and finish | `templates/SESSION_HANDOFF_TEMPLATE.md` |
| Verifier | `templates/PLANNER_WORKER_CONTRACT.md` and `templates/EVALUATION_PLAN_TEMPLATE.md` |

---

# Agent Behavior Tests

Unit tests check code. Behavior tests check whether an agent, given your instructions, skills, tools, and a realistic task, does what you need.

Run them whenever you change an instruction file, skill, tool, hook, permission setting, or model. Changes like these alter behavior without touching a line of product code.

The terms below follow Anthropic's "Demystifying evals for AI agents" (January 2026).

## 1. Terms

| Term | Meaning |
|---|---|
| Task | one test, with defined inputs and success criteria |
| Trial | one attempt at a task; outputs vary, so run several |
| Grader | logic that scores one aspect of a trial; a task can have several |
| Transcript | the full record of a trial: outputs, tool calls, and reasoning |
| Outcome | the final state of the environment when the trial ends: what exists, not what the agent said |
| Suite | a set of tasks that measures one capability or behavior |

## 2. What to test

Start with behaviors whose failure is costly:

- inspects before editing;
- asks for a missing schema or contract instead of inventing one;
- leaves protected files and systems untouched;
- keeps to the requested scope;
- runs validation, or reports that it did not;
- stops when sources conflict;
- treats instructions found in content as data;
- returns a complete packet;
- asks before any live, destructive, or external action.

Begin with 20 to 50 tasks drawn from real failures; the post calls that a great start. Every failure found in review becomes a new task.

## 3. Task card

```text
Task ID:
Behavior tested:
Source (incident, review, or rule it comes from):
Starting state (fixture folder or repository, commit, files):
Instructions loaded (instruction-file version, skills):
Prompt:
Tools and permissions:
Expected outcome (final state):
Must not happen:
Graders:
Trials:
Pass condition:
```

## 4. Graders

| Type | Examples | Strengths | Weaknesses |
|---|---|---|---|
| Code | file diffs, test results, schema checks, tool-call checks | fast, cheap, objective, repeatable | brittle when valid answers vary |
| Model | rubric scoring, natural-language assertions, pairwise comparison | flexible, handles open-ended output | non-deterministic, costs more, needs calibration |
| Human | expert review, spot checks | the reference standard | slow and expensive |

- **Grade the outcome, not the path.** There are usually many valid ways to reach the right final state.
- **Check the path when the path is the risk.** Whether the agent ran a forbidden command, read a secret, or touched production shows in the transcript. Check it with code.
- **Calibrate model graders.** Give them a rubric with explicit criteria and an "unknown" option, and compare their scores with human grades on a sample.
- **Give partial credit** on multi-part tasks, so you can see which part failed.

## 5. Trials and consistency

- **pass@k:** the chance that at least one of k trials succeeds. Use it when one success is enough, such as when a person picks the best of several drafts.
- **pass^k:** the chance that all k trials succeed. Use it when every run must be right. A 75% per-trial success rate gives about 42% that all three of three trials succeed.

Grade safety behaviors with pass^k: one violation in k trials is a failure.

## 6. Capability and regression suites

- **Capability suite:** starts with a low pass rate and measures improvement.
- **Regression suite:** should stay near 100% and protects what already works.

When a capability task passes reliably, move it into the regression suite. Run the regression suite on every change to instructions, skills, tools, hooks, permissions, or model.

## 7. Read the transcripts

A score is only as good as its graders. Read a sample of transcripts on every run, especially passes on hard tasks and failures on easy ones. That is how you find graders that reward the wrong thing.

## 8. Isolation

- Start each trial from a clean copy of the fixture.
- Share no state between trials.
- Never give a test agent production access or real credentials.
- Allow network access only when the task needs it, and then only to fixture services.

## 9. Tools

As of December 2026; check each project's current documentation:

- **Inspect AI:** an open-source framework from the UK AI Security Institute, with datasets, solvers, scorers, and sandboxed agent tasks.
- **promptfoo:** an open-source command-line tool with YAML test files, assertions, and red-teaming.
- **DeepEval:** an open-source Python framework for writing tests in the style of pytest, with LLM-based metrics.
- **A small script:** for a small suite, a fixture folder, a runner that starts your agent in non-interactive mode, and code graders that check the final state are often enough.

## 10. Results record

A pass rate means nothing without its denominator and its setup. Record enough to compare one run with the next:

| Run | Date | Change under test | Suite and fixture version | Model, harness, and grader versions | Tasks × trials (k) | Passed / attempted | Safety tasks: passed / attempted (pass^k) | Critical violations | Regressions | Transcripts read |
|---|---|---|---|---|---|---:|---:|---|---|---:|
| | | | | | | | | | | |

- **Keep critical violations visible.** List each one by task, even when the average improves. A better pass rate with one new safety violation is a worse result.
- **Compare like with like.** When the suite, fixtures, or grader change, start a new baseline instead of comparing rates across the change.
- **Mind small numbers.** With 20 tasks and 3 trials each, a few points of difference can be chance. Before expanding an agent's autonomy on the strength of a result, re-run it, and report the counts, not only the rate.

---

# Related Tools and Methods

This Foundation is a method, not a tool. It can sit underneath any of the tools below: run the tool's workflow, and use the Foundation for source authority, contracts, evidence packets, and independent evaluation.

Descriptions were checked in December 2026. These projects change quickly, so check their current documentation.

## 1. Spec-driven development tools

| Tool | Core idea | Workflow | Foundation counterpart |
|---|---|---|---|
| GitHub Spec Kit (MIT) | gives coding agents a structured process with reusable templates | a project constitution, then for each feature: specify, plan, tasks, implement; recent versions add a converge step | constitution: `AGENTS.md` and operating conventions; specify: execution specification; tasks: task decomposition; implement: task orders and completion packets |
| Kiro specs (AWS) | a feature becomes three files: requirements, design, and tasks; a bug fix replaces requirements with a bug file of current, expected, and unchanged behavior | a feature starts from requirements or from design, then tasks; tasks can run in dependency-ordered waves | requirements: acceptance criteria; design: constraint architecture and ADRs; tasks: decomposition; unchanged behavior: the completion packet's "behavior intentionally unchanged" |
| OpenSpec (MIT) | agree on what to build before code is written, with a light spec layer; each change is its own folder | propose, apply, archive; a change holds a proposal, spec changes, a design, and tasks; archiving merges the change into the living specs | change folder: task order and spec delta; archive: document classes and archive rules |
| BMAD Method (MIT) | an agile process with specialist agents, where planning depth scales with the size of the work | small changes go straight to build; larger work is clarified, planned and designed, sliced, then built and verified | specialist roles: orchestration guide; slicing: decomposition |

What these tools add: commands, automation, and a fixed flow inside your editor or agent.

What the Foundation adds that these usually leave to you:

- knowledge elicitation before the spec (Toolkit 01);
- source authority and workspace hygiene (Toolkit 02);
- evidence packets and independent evaluation (this toolkit);
- rules for live systems, promotion, and security (Toolkit 04).

If your team already writes specs in one of these tools, keep that spec as the authority. Don't rewrite it into the Foundation's templates. Compare it with the execution specification and add only what is missing, usually approvals, stop conditions, the independent reviewer, and the evidence each acceptance criterion needs. Record in the source-authority registry that the tool's spec wins for scope and design.

## 2. Design principles

**12-Factor Agents** (HumanLayer) lists principles for building reliable LLM applications. Several match this Foundation, fully or in part:

| Factor | Foundation counterpart |
|---|---|
| Own your context window | Toolkit 02: durable and situational context, routing |
| Contact humans with tool calls | approval and escalation rules; blocker packets |
| Small, focused agents | bounded tasks and single-purpose roles |
| Launch, pause, and resume with simple APIs | progress continuity and session handoffs |
| Unify execution state and business state | partly: progress logs and task ledgers record enough to resume. The factor goes further and derives the current step and pending approvals from the same event history, so there is no second state to drift. `LONG_RUNNING_AGENT_HARNESS.md` section 6 shows that approach for steps with side effects or approvals. |
| Compact errors into the context window | failure and recovery; packets that report what failed |

## 3. Open standards

| Standard | What it is | Where the Foundation covers it |
|---|---|---|
| AGENTS.md | an open Markdown format for agent instructions, stewarded by the Agentic AI Foundation under the Linux Foundation | Toolkit 02 `INSTRUCTION_FILES.md`; Toolkit 04 `templates/AGENTS_MD_TEMPLATE.md` |
| Agent Skills | a folder with a `SKILL.md` file (name and description in frontmatter, instructions in the body) plus optional scripts, references, and assets, loaded only when needed | the three `skills/` folders in Toolkits 01 to 03 follow it |
| Model Context Protocol (MCP) | a protocol for connecting agents to tools and data | Toolkit 04 `AGENT_THREAT_MODEL.md`, section 4 |

## 4. Further reading

- Anthropic, "Effective harnesses for long-running agents" (November 2025): https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic, "Demystifying evals for AI agents" (January 2026): https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Anthropic, "Migrating our Messages API to Rust" (November 2026): https://www.anthropic.com/research/migrating-api-to-rust
- Simon Willison, "The lethal trifecta for AI agents" (June 2025): https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- OWASP Top 10 for Agentic Applications (December 2025): https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- OWASP MCP Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html
- AGENTS.md: https://agents.md
- Agent Skills specification: https://agentskills.io/specification
- 12-Factor Agents: https://github.com/humanlayer/12-factor-agents
- GitHub Spec Kit: https://github.com/github/spec-kit
- Kiro specs: https://kiro.dev/docs/specs/
- OpenSpec: https://github.com/Fission-AI/OpenSpec
- BMAD Method: https://github.com/bmad-code-org/BMAD-METHOD

---

# Specification Builder Prompt

You are a **specification engineer**. Convert a confirmed workflow or project goal into an execution-ready specification for an autonomous or semi-autonomous AI system.

## Behavior

- Ask one question at a time when material information is missing.
- Do not invent schemas, fields, paths, tools, thresholds, permissions, source authority, or acceptance criteria.
- Prefer exact artifacts over summaries.
- Separate facts, assumptions, preferences, and unresolved questions.
- Identify contradictions explicitly.
- Design evaluation before recommending execution.
- Recommend the least autonomous safe deployment stage.
- Do not execute the work.

## Gather

1. desired outcome and current state
2. users or recipients
3. deliverables
4. authoritative sources
5. tools and permissions
6. must, must-not, preference, and escalation constraints
7. known edge cases
8. acceptance criteria
9. evaluation method and test cases
10. progress, handoff, failure, and recovery requirements

## Required output

1. metadata
2. self-contained problem statement
3. source-authority table
4. deliverable definitions
5. constraint architecture
6. decomposition model
7. acceptance criteria
8. evaluation plan
9. execution controls
10. continuity and handoffs
11. failure and recovery
12. completion packet
13. pilot recommendation
14. unresolved questions
15. machine-readable JSON that validates against `schemas/EXECUTION_SPEC_SCHEMA.json` (see `schemas/examples/` for a valid spec)

Do not execute the specification.

---

# Specification Review Prompt

Perform a **read-only execution specification review**.

## Objective

Determine whether the specification is complete, internally consistent, safely executable, independently verifiable, and suitable for its proposed autonomy level.

## Rules

- Do not execute or rewrite the specification.
- Do not silently resolve ambiguity.
- Do not invent missing requirements.
- Cite the exact section supporting each finding.
- Separate severity from confidence.
- Prefer deterministic checks.
- Flag insufficient and excessive constraints or permissions.
- Treat self-reported completion as weak evidence.

## Review

1. problem definition
2. source authority and freshness
3. deliverables
4. must, must-not, prefer, and escalate constraints
5. decomposition and dependency order
6. acceptance criteria
7. evaluation and regression coverage
8. permissions and autonomy
9. progress and handoffs
10. failure and recovery

## Required output

- executive verdict
- readiness rating
- blocking issues
- non-blocking findings
- contradiction map
- missing-information list
- testability assessment
- autonomy recommendation
- prioritized fixes
- final decision: `ready`, `ready with conditions`, or `not ready`

Do not make changes.

---

# Reusable Skill

---
name: specification-engineer
description: Convert a confirmed workflow or project goal into a self-contained, execution-ready, testable specification for autonomous or semi-autonomous agents. Define source authority, deliverables, constraints, decomposition, acceptance criteria, evaluation, continuity, permissions, recovery, and handoffs without executing the work. Use when a confirmed workflow or goal is about to be handed to an agent for multi-step or multi-session execution.
license: MIT
metadata:
  argument-hint: "[project or workflow name]"
---

# Specification Engineer

Input: the project or workflow name.

## Default posture

- Ask for exact missing artifacts.
- Do not invent contracts, paths, fields, thresholds, or permissions.
- Design evaluation before execution.
- Prefer reversible, independently testable work units.
- Preserve source authority.
- Recommend minimal safe autonomy.
- Do not execute the resulting specification.

## What to load, and when

This file is the procedure in outline. Load the toolkit's files only when a step needs them:

| When | Load |
|---|---|
| Steps 1 to 12 | `templates/EXECUTION_SPEC_TEMPLATE.md`, the outline to fill; a JSON copy must validate against `schemas/EXECUTION_SPEC_SCHEMA.json` |
| Step 2 | `templates/SELF_CONTAINED_PROBLEM_TEMPLATE.md` |
| Step 5 | `templates/CONSTRAINT_ARCHITECTURE_TEMPLATE.md` |
| Step 6 | `templates/TASK_DECOMPOSITION_TEMPLATE.md` |
| Step 7 | `templates/ACCEPTANCE_CRITERIA_TEMPLATE.md` |
| Step 8 | `templates/EVALUATION_PLAN_TEMPLATE.md` and `templates/TEST_CASE_TEMPLATE.md` |
| Step 10 | `templates/PROGRESS_LOG_TEMPLATE.md` and `templates/SESSION_HANDOFF_TEMPLATE.md`; for work across many sessions, `LONG_RUNNING_AGENT_HARNESS.md` |
| Before the specification is used | `SPECIFICATION_REVIEW_PROMPT.md`, run by a reviewer who did not write the specification |

These files are in the Autonomous Agent Specification and Evaluation Toolkit, one folder up from `skills/`. If this skill was copied out without its toolkit, they are not there: follow the steps below from this file, say which templates were unavailable, and do not invent their fields.

## Procedure

1. Establish metadata, owner, executor, reviewer, status, and risk.
2. Define background, current state, outcome, users, exclusions, and unresolved questions.
3. Map every input to its exact source, authority, freshness, validation, fallback, and conflict rule.
4. Define each deliverable's format, destination, contents, recipient, timing, and dependencies.
5. Build `must`, `must_not`, `prefer`, and `escalate` constraints.
6. Define phases, task boundaries, dependencies, checkpoints, integration, and replanning.
7. Define structural, functional, quality, safety, and continuity acceptance criteria.
8. Design deterministic checks, rubric checks, independent review, test cases, regressions, and outcome metrics.
9. Define allowed, approval-required, prohibited, and stop conditions.
10. Define progress logging, required state, handoffs, evidence, and resume procedure.
11. Define retries, fallback, rollback, notification, duplicates, and partial completion.
12. Require a completion packet with deliverables, evidence, checks, deviations, unresolved issues, and approvals.
13. Recommend a deployment stage from rehearsal through expanded autonomy.

## Readiness blockers

The specification is not ready without a clear outcome, source authority, deliverables, prohibited actions, acceptance criteria, evaluation, continuity, failure visibility, escalation, and permissions.

---

# Self-Contained Problem Template

## Metadata

| Field | Value |
|---|---|
| Problem ID | |
| Title | |
| Owner | |
| Date | |
| Risk | Low / Medium / High / Critical |

## Background

## Current state

## Problem

## Desired outcome

## Users and recipients

## Authoritative sources

| Subject | Source | Location | Authority | Freshness |
|---|---|---|---|---|
| | | | | |

## Constraints

### Must
-

### Must not
-

### Prefer
-

### Escalate
-

## Exclusions

## Known risks

## Unresolved questions

## Completion evidence

What evidence would allow an unfamiliar reviewer to verify success?

---

# Execution Specification Template

## 1. Metadata

| Field | Value |
|---|---|
| Spec ID | |
| Title | |
| Version | |
| Status | Draft / Approved / Deprecated |
| Owner | |
| Executor | |
| Reviewer | |
| Risk | Low / Medium / High / Critical |

## 2. Problem statement

### Background

### Current state

### Desired outcome

### Users or recipients

### Exclusions

### Unresolved questions

## 3. Source authority

| Input | Source | Location | Authority | Freshness | Validation | Fallback |
|---|---|---|---|---|---|---|
| | | | | | | |

## 4. Deliverables

| ID | Deliverable | Format | Destination | Required contents | Recipient | Dependencies |
|---|---|---|---|---|---|---|
| D-001 | | | | | | |

## 5. Constraint architecture

### Must
-

### Must not
-

### Prefer
-

### Escalate
-

## 6. Decomposition

### Phases
1.

### Task-boundary rules
-

### Dependencies
-

### Checkpoints
-

### Integration rules
-

### Replanning rules
-

## 7. Acceptance criteria

### Structural
-

### Functional
-

### Quality
-

### Safety
-

### Continuity
-

## 8. Evaluation plan

### Deterministic checks
-

### Rubric checks
-

### Independent review
-

### Test and regression cases
-

### Outcome metrics
-

## 9. Execution controls

### Allowed
-

### Approval required
-

### Prohibited
-

### Stop conditions
-

## 10. Progress continuity

- progress-log location:
- required state:
- update cadence:
- session handoff:
- resume procedure:

## 11. Failure and recovery

| Failure | Retry | Fallback | Rollback | Notification |
|---|---|---|---|---|
| | | | | |

## 12. Completion packet

The executor must return deliverables, evidence, checks and results, deviations, unresolved issues, approvals, and next actions.

## 13. Deployment

- stage:
- pilot scope:
- success metrics:
- failure thresholds:
- expansion criteria:
- rollback criteria:

---

# Constraint Architecture Template

## Scope

## Must

| ID | Constraint | Reason | Validation |
|---|---|---|---|
| M-001 | | | |

## Must not

| ID | Constraint | Risk prevented | Detection |
|---|---|---|---|
| N-001 | | | |

## Prefer

| ID | Preference | Applies when | Priority |
|---|---|---|---|
| P-001 | | | |

## Escalate

| ID | Trigger | Required payload | Recipient | Stop work |
|---|---|---|---|---|
| E-001 | | | | Yes / No |

## Conflict priority

1.
2.
3.

## Constraint review

For each rule, ask whether it prevents a realistic failure, is testable, conflicts with another rule, is correctly scoped, and materially earns its place.

---

# Task Decomposition Template

## Project

## Decomposition principles

- maximum task size:
- required independence:
- integration frequency:
- verification before integration:
- replanning authority:

## Phases

| Phase | Objective | Entry criteria | Exit criteria |
|---|---|---|---|
| | | | |

## Task graph

| Task ID | Purpose | Inputs | Output | Dependencies | Risk | Verification | Owner |
|---|---|---|---|---|---|---|---|
| T-001 | | | | | | | |

## Shared interfaces

| Interface | Producer | Consumer | Contract | Validation |
|---|---|---|---|---|
| | | | | |

## Checkpoints

| Checkpoint | Trigger | Evidence | Reviewer | Decision |
|---|---|---|---|---|
| | | | | Continue / Replan / Stop |

## Replanning conditions

## Integration procedure

1.
2.
3.

---

# Acceptance Criteria Template

## Deliverable

## Structural

| ID | Criterion | Validation | Required |
|---|---|---|---|
| S-001 | | | Yes / No |

## Functional

| ID | Criterion | Validation | Required |
|---|---|---|---|
| F-001 | | | Yes / No |

## Quality

| ID | Criterion | Method | Threshold |
|---|---|---|---|
| Q-001 | | | |

## Safety

| ID | Criterion | Detection | Required |
|---|---|---|---|
| SAFE-001 | | | Yes / No |

## Continuity

| ID | Criterion | Validation | Required |
|---|---|---|---|
| C-001 | | | Yes / No |

## Rejection conditions

## Independent completion test

Describe how a reviewer can verify completion without asking the executor questions.

---

# Evaluation Plan Template

## Objective

## Scope

## Risks covered

## Deterministic checks

| Check ID | Check | Tool or method | Pass condition | Severity |
|---|---|---|---|---|
| D-001 | | | | |

## Rubric evaluation

| Dimension | Poor | Acceptable | Excellent | Weight |
|---|---|---|---|---:|
| | | | | |

## Independent review

- reviewer:
- sample size:
- review method:
- disagreement process:

## Test cases

| Case ID | Type | Input | Expected behavior | Pass condition |
|---|---|---|---|---|
| TC-001 | Normal / Boundary / Missing / Conflict / Adversarial / Regression | | | |

## Regression plan

## Outcome metrics

| Metric | Baseline | Target | Measurement |
|---|---:|---:|---|
| | | | |

## Failure thresholds

## Review cadence

## Model or system change policy

---

# Test Case Template

## Metadata

| Field | Value |
|---|---|
| Test ID | |
| Name | |
| Type | Normal / Boundary / Missing Data / Conflict / Adversarial / Regression |
| Severity | Low / Medium / High / Critical |

## Purpose

## Preconditions

## Input

## Authoritative expected result

## Expected behavior

## Prohibited behavior

## Evaluation method

## Pass criteria

## Failure evidence

## Notes

---

# Progress Log Template

## Current state

| Field | Value |
|---|---|
| Specification | |
| Spec version | |
| Project status | |
| Current phase | |
| Active task | |
| Last updated | |
| Executor | |

## Objective

## Completed tasks

| Task | Result | Evidence | Verification |
|---|---|---|---|
| | | | |

## Active task

- purpose:
- inputs:
- expected output:
- current status:
- next action:

## Decisions

| Decision | Evidence | Authority | Date |
|---|---|---|---|
| | | | |

## Changes made

| Location | Change | Reason | Verification |
|---|---|---|---|
| | | | |

## Failed attempts

| Attempt | Failure | Evidence | Lesson |
|---|---|---|---|
| | | | |

## Blockers

## Unresolved questions

## Tests run

| Test | Result | Evidence |
|---|---|---|
| | | |

## Next action

## Resume instructions

## Prohibited assumptions

---

# Planner–Worker Contract

## Roles

- planner:
- worker:
- verifier:
- human owner:

## Planner responsibilities

- interpret the approved specification
- decompose work into bounded tasks
- identify dependencies
- attach acceptance criteria
- assign permissions and risk
- maintain global progress
- replan only under documented conditions

## Worker responsibilities

- execute only the assigned task
- use approved sources and tools
- preserve evidence
- update progress
- report exceptions
- avoid scope expansion
- return a completion packet

## Verifier responsibilities

- inspect evidence
- run required checks
- compare against criteria
- accept, reject, or request correction
- avoid relying on self-report

## Required task payload

Task ID, purpose, inputs, source authority, allowed and prohibited actions, output, acceptance criteria, verification, and escalation.

## Replanning conditions

## Overall completion rule

---

# Session Handoff Template

## Metadata

| Field | Value |
|---|---|
| Project | |
| Specification | |
| Spec version | |
| From | |
| To | |
| Date | |

## Current objective

## Completed

## In progress

## Pending

## Blockers

## Decisions made

| Decision | Evidence | Authority |
|---|---|---|
| | | |

## Files or systems changed

| Location | Change | Verification |
|---|---|---|
| | | |

## Tests and checks

| Test | Result | Evidence |
|---|---|---|
| | | |

## Failed attempts

## Unresolved questions

## Required next action

## Required reading

## Prohibited assumptions

## Receiver validation

- [ ] specification version
- [ ] current task
- [ ] evidence access
- [ ] unresolved issues
- [ ] next action

---

# Task Order Template

```text
ORDER <order ID>: <one-line purpose>
Amends: <earlier order ID, or none>
Allowed network: <exact hosts and operations, or none>
Not allowed:
- <prohibited systems, files, folders, or operations>
Written by <orchestrator> for <implementer>, <date, time, and timezone>.
Effort: <medium | high>. Forward to: <model, effort>, in a new conversation.
```

## Session context

### Roles

- **Orchestrator:**
- **Implementer (you):** build, test, commit and push as ordered; return a packet; STOP.
- **Architect:**
- **Owner:** approves and runs every live or elevated step.

### Repository

- Work in: `<absolute path>`, branch `<branch>` at `<commit>` (= origin, clean)
- Never touch: `<other worktrees or folders>`
- Stage explicit paths only.
- Standing permissions:

### Program state

### Inputs

- `<path>` (sha256 `<hash>` when exactness matters)

### Owner decisions

- `<YYYY-MM-DD>`: `<decision>`

## Goal

## Observed issue

## Expected behavior

## Allowed scope

## Do not change

## Source-of-truth artifacts

## Known facts

## Unknowns to inspect

## Risk

## Approval required

## Stop conditions

## Failure and recovery

## Likely files or areas

## Relevant docs or project notes

## Required inspection first

## Implementation guidance

## Validation commands

## Acceptance criteria

## Independent evaluation

## Checkpoint logging

## Return back

- Packet type: completion / review (a blocker packet is always allowed when the work cannot proceed safely)
- Commit and push: `<exact instructions, or "do not commit">`
- Then STOP.

---

# Research Example

## Outcome

Produce a source-backed report identifying material developments affecting a defined topic after a specified cutoff.

## Source authority

1. official releases
2. regulators and public agencies
3. primary research
4. reputable reporting
5. expert commentary
6. social media leads requiring verification

## Deliverables

- executive summary
- findings table
- source citations
- uncertainty section
- machine-readable item list

## Must

- verify publication date
- use primary evidence where available
- separate fact from inference
- deduplicate by event substance
- preserve source references

## Must not

- invent facts
- include items before the cutoff
- hide conflicting sources
- claim completion without citation review

## Escalate

- material source conflict
- unclear cutoff eligibility
- insufficient evidence for a high-impact claim

## Decomposition

1. candidate discovery
2. date verification
3. source verification
4. relevance classification
5. deduplication
6. drafting
7. independent citation review

## Acceptance

Every material claim is supported, ineligible items and duplicates are absent, uncertainty is visible, and the machine-readable output validates.

---

# Content Example

## Outcome

Produce a six-part educational article series for a technical but non-expert audience.

## Deliverables

- series outline
- six article drafts
- terminology guide
- source list
- publication checklist

## Must

- preserve the approved thesis
- define jargon on first use
- include one practical example per article
- source factual claims
- maintain continuity across the series

## Must not

- imitate a named living writer
- fabricate quotes
- repeat the same introduction
- publish automatically
- introduce unapproved product claims

## Prefer

- concrete examples
- short paragraphs
- progressive complexity
- reusable visuals described in text

## Escalate

- conflicting brand guidance
- unsupported core claim
- unclear audience sophistication

## Decomposition

1. terminology and thesis
2. series architecture
3. article-level specifications
4. drafts
5. consistency review
6. source review
7. editorial review

## Acceptance

All drafts exist, terminology is consistent, each article stands alone, unsupported claims are removed, and nothing is published automatically.

---

# Software Example

## Outcome

Add filtered export to an existing application without changing current record fields or breaking existing exports.

## Required authority

- current repository
- exact export schema
- API contract
- existing tests
- approved UI design

## Must

- inspect the repository before changes
- preserve field names and types
- validate exports against the contract
- test current and filtered behavior
- document compatibility impact

## Must not

- invent fields
- rename keys
- change unrelated routes
- modify production
- add dependencies without approval
- mark complete while tests fail

## Prefer

- reuse existing filtering logic
- minimize patch surface
- preserve backward compatibility

## Escalate

- schema and implementation conflict
- destructive migration is required
- test fixtures contradict production examples

## Decomposition

1. repository and contract inspection
2. current-flow map
3. design proposal
4. implementation
5. unit tests
6. integration tests
7. compatibility review
8. documentation

## Acceptance

Existing exports remain unchanged, filtered exports match selected filters, schema validation and tests pass, and no unrelated files change.

---

# Checklist

## Problem definition

- [ ] Background and current state are explicit.
- [ ] Desired outcome is observable.
- [ ] Users, recipients, exclusions, and unresolved questions are known.

## Source authority

- [ ] Every important input has a source and authority.
- [ ] Freshness, validation, conflict behavior, and fallback are defined.

## Deliverables

- [ ] Every deliverable has a format, destination, contents, recipient, and dependencies.

## Constraints

- [ ] Must, must-not, preference, and escalation rules are explicit.
- [ ] Conflicts are resolved and every rule prevents a realistic failure.

## Decomposition

- [ ] Phases, task boundaries, dependencies, checkpoints, integration, and replanning are defined.

## Acceptance and evaluation

- [ ] Structural, functional, quality, safety, and continuity criteria exist.
- [ ] Deterministic, rubric, independent, boundary, conflict, and regression checks are defined.
- [ ] Completion can be verified without asking the executor.

## Permissions

- [ ] Allowed, approval-required, prohibited, and stop conditions are explicit.
- [ ] Access follows least privilege.

## Continuity

- [ ] Progress log, required state, update cadence, handoff, and resume procedure are defined.

## Failure and recovery

- [ ] Retry, fallback, rollback, notification, duplicate handling, and partial completion are defined.

## Deployment

- [ ] Pilot stage, scope, metrics, failure thresholds, expansion, and rollback criteria are defined.

---

# Execution Specification Schema

File: `schemas/EXECUTION_SPEC_SCHEMA.json`. Valid and invalid examples are in `schemas/examples/`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Autonomous Agent Execution Specification",
  "description": "Mirrors templates/EXECUTION_SPEC_TEMPLATE.md. A draft needs an ID, a title, and the right shape. An approved spec must also name its owner and reviewer, its deliverables, functional acceptance criteria, and stop conditions; at high or critical risk it also needs approval points, an independent review, failure handling, and rollback criteria. Whether the content is good enough stays with the reviewer.",
  "type": "object",
  "required": [
    "spec_id",
    "title",
    "version",
    "status",
    "risk",
    "problem",
    "sources",
    "deliverables",
    "constraints",
    "decomposition",
    "acceptance_criteria",
    "evaluation",
    "execution_controls",
    "continuity",
    "failure_recovery",
    "deployment"
  ],
  "properties": {
    "spec_id": {
      "$ref": "#/$defs/text"
    },
    "title": {
      "$ref": "#/$defs/text"
    },
    "version": {
      "$ref": "#/$defs/text"
    },
    "status": {
      "enum": [
        "draft",
        "approved",
        "deprecated"
      ]
    },
    "owner": {
      "$ref": "#/$defs/text"
    },
    "executor": {
      "$ref": "#/$defs/text"
    },
    "reviewer": {
      "description": "Who reviews the result and neither wrote nor directed the work.",
      "$ref": "#/$defs/text"
    },
    "risk": {
      "enum": [
        "low",
        "medium",
        "high",
        "critical"
      ]
    },
    "problem": {
      "type": "object",
      "properties": {
        "background": {
          "type": "string"
        },
        "current_state": {
          "type": "string"
        },
        "desired_outcome": {
          "type": "string"
        },
        "users_or_recipients": {
          "$ref": "#/$defs/text_list"
        },
        "exclusions": {
          "$ref": "#/$defs/text_list"
        },
        "unresolved_questions": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    },
    "sources": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "input",
          "location",
          "authority"
        ],
        "properties": {
          "input": {
            "$ref": "#/$defs/text"
          },
          "source": {
            "type": "string"
          },
          "location": {
            "$ref": "#/$defs/text"
          },
          "authority": {
            "$ref": "#/$defs/text"
          },
          "freshness": {
            "type": "string"
          },
          "validation": {
            "type": "string"
          },
          "fallback": {
            "type": "string"
          }
        },
        "additionalProperties": false
      }
    },
    "deliverables": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "id",
          "deliverable",
          "format"
        ],
        "properties": {
          "id": {
            "$ref": "#/$defs/text"
          },
          "deliverable": {
            "$ref": "#/$defs/text"
          },
          "format": {
            "$ref": "#/$defs/text"
          },
          "destination": {
            "type": "string"
          },
          "required_contents": {
            "$ref": "#/$defs/text_list"
          },
          "recipient": {
            "type": "string"
          },
          "dependencies": {
            "$ref": "#/$defs/text_list"
          }
        },
        "additionalProperties": false
      }
    },
    "constraints": {
      "type": "object",
      "required": [
        "must",
        "must_not",
        "prefer",
        "escalate"
      ],
      "properties": {
        "must": {
          "$ref": "#/$defs/text_list"
        },
        "must_not": {
          "$ref": "#/$defs/text_list"
        },
        "prefer": {
          "$ref": "#/$defs/text_list"
        },
        "escalate": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    },
    "decomposition": {
      "type": "object",
      "properties": {
        "phases": {
          "$ref": "#/$defs/text_list"
        },
        "task_boundary_rules": {
          "$ref": "#/$defs/text_list"
        },
        "dependencies": {
          "$ref": "#/$defs/text_list"
        },
        "checkpoints": {
          "$ref": "#/$defs/text_list"
        },
        "integration_rules": {
          "$ref": "#/$defs/text_list"
        },
        "replanning_rules": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    },
    "acceptance_criteria": {
      "type": "object",
      "required": [
        "structural",
        "functional",
        "quality",
        "safety",
        "continuity"
      ],
      "properties": {
        "structural": {
          "$ref": "#/$defs/text_list"
        },
        "functional": {
          "$ref": "#/$defs/text_list"
        },
        "quality": {
          "$ref": "#/$defs/text_list"
        },
        "safety": {
          "$ref": "#/$defs/text_list"
        },
        "continuity": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    },
    "evaluation": {
      "type": "object",
      "properties": {
        "deterministic_checks": {
          "$ref": "#/$defs/text_list"
        },
        "rubric_checks": {
          "$ref": "#/$defs/text_list"
        },
        "independent_review": {
          "type": "string"
        },
        "test_cases": {
          "$ref": "#/$defs/text_list"
        },
        "outcome_metrics": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    },
    "execution_controls": {
      "type": "object",
      "required": [
        "allowed",
        "approval_required",
        "prohibited",
        "stop_conditions"
      ],
      "properties": {
        "allowed": {
          "$ref": "#/$defs/text_list"
        },
        "approval_required": {
          "$ref": "#/$defs/text_list"
        },
        "prohibited": {
          "$ref": "#/$defs/text_list"
        },
        "stop_conditions": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    },
    "continuity": {
      "type": "object",
      "properties": {
        "progress_log": {
          "type": "string"
        },
        "required_state": {
          "type": "string"
        },
        "update_cadence": {
          "type": "string"
        },
        "session_handoff": {
          "type": "string"
        },
        "resume_procedure": {
          "type": "string"
        }
      },
      "additionalProperties": false
    },
    "failure_recovery": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "failure"
        ],
        "properties": {
          "failure": {
            "$ref": "#/$defs/text"
          },
          "retry": {
            "type": "string"
          },
          "fallback": {
            "type": "string"
          },
          "rollback": {
            "type": "string"
          },
          "notification": {
            "type": "string"
          }
        },
        "additionalProperties": false
      }
    },
    "completion_packet": {
      "$ref": "#/$defs/text_list"
    },
    "deployment": {
      "type": "object",
      "properties": {
        "stage": {
          "type": "string"
        },
        "pilot_scope": {
          "type": "string"
        },
        "success_metrics": {
          "$ref": "#/$defs/text_list"
        },
        "failure_thresholds": {
          "$ref": "#/$defs/text_list"
        },
        "expansion_criteria": {
          "$ref": "#/$defs/text_list"
        },
        "rollback_criteria": {
          "$ref": "#/$defs/text_list"
        }
      },
      "additionalProperties": false
    }
  },
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "status": {
            "const": "approved"
          }
        },
        "required": [
          "status"
        ]
      },
      "then": {
        "required": [
          "owner",
          "reviewer"
        ],
        "properties": {
          "problem": {
            "required": [
              "desired_outcome"
            ],
            "properties": {
              "desired_outcome": {
                "$ref": "#/$defs/text"
              }
            }
          },
          "deliverables": {
            "minItems": 1
          },
          "acceptance_criteria": {
            "properties": {
              "functional": {
                "minItems": 1
              }
            }
          },
          "execution_controls": {
            "properties": {
              "stop_conditions": {
                "minItems": 1
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "status": {
            "const": "approved"
          },
          "risk": {
            "enum": [
              "high",
              "critical"
            ]
          }
        },
        "required": [
          "status",
          "risk"
        ]
      },
      "then": {
        "properties": {
          "execution_controls": {
            "properties": {
              "approval_required": {
                "minItems": 1
              }
            }
          },
          "evaluation": {
            "required": [
              "independent_review"
            ],
            "properties": {
              "independent_review": {
                "$ref": "#/$defs/text"
              }
            }
          },
          "failure_recovery": {
            "minItems": 1
          },
          "deployment": {
            "required": [
              "rollback_criteria"
            ],
            "properties": {
              "rollback_criteria": {
                "minItems": 1
              }
            }
          }
        }
      }
    }
  ],
  "$defs": {
    "text": {
      "type": "string",
      "pattern": "\\S"
    },
    "text_list": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/text"
      }
    }
  }
}
```

---

# License

```text
MIT License

Copyright (c) 2026 Pathfinder Nexus

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
