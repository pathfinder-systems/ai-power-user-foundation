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
