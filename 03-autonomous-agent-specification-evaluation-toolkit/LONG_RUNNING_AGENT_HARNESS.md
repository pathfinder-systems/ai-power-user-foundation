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

## 6. Limits

- Verification tools have blind spots. The post notes that its browser automation could not see browser-native alert dialogs. List what your checks cannot see and cover it another way.
- Unattended runs over many sessions still need the specification's stop conditions, approvals, and permission limits.
- Budget sessions and cost. Stop and report when the failing count stops falling.

## 7. How it maps to this toolkit

| Harness piece | Toolkit template |
|---|---|
| Feature list | `templates/ACCEPTANCE_CRITERIA_TEMPLATE.md`, in executable form |
| Progress file | `templates/PROGRESS_LOG_TEMPLATE.md`, in a lighter form |
| Session start and finish | `templates/SESSION_HANDOFF_TEMPLATE.md` |
| Verifier | `templates/PLANNER_WORKER_CONTRACT.md` and `templates/EVALUATION_PLAN_TEMPLATE.md` |
