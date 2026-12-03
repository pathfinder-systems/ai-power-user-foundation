# Operating Conventions

These conventions come from running AI agents on a real, long-lived project with several agents, a non-coding owner, live systems, and months of handoffs. Each one is here because leaving it out caused a real failure.

They are **defaults, each with a reason**, not a checklist.

- When a reason clearly does not apply, use judgment and say so in the completion packet or reply.
- Safety walls (the hard rules in your repository guidance) are different: they stay non-negotiable.
- Situational traps, such as a host quirk or a tool bug, belong in the runbook or owner document for that system, not here.

## Which of these you need

Scale the process to the work:

| Situation | Use |
|---|---|
| One person, one session, a small reversible change such as a documentation edit | scoping (section 1), real test counts, and a short packet with `n/a` where a field doesn't apply |
| Several sessions or agents sharing a repository | add `checklists/GIT_SESSION.md` and exact git facts |
| An orchestrator directing implementers | add Toolkit 03's `ORCHESTRATION_GUIDE.md` and its task orders |
| A change to a name that other files depend on | add `CODE_GRAPH_WORKFLOW.md` |
| Live systems, promotion, or irreversible steps | all of this document, independent review, and `checklists/PROMOTION_GATES.md` |

The evidence rule doesn't shrink with the work: whatever the size, say what you checked and what you didn't.

## 1. Scoping before work

### Map the real scope before writing or accepting a task

Before ordering or starting a change, find:

- every caller of the thing being changed;
- every route, job, or interface that serves the same data;
- downstream validators and consumers, including mirrors in other languages, fixtures, and generated clients;
- the tests that pin the old behavior, and what should happen to each one;
- hash pins, inventories, and registries that list the thing by name.

**Why:** a scope gap found by the implementer costs a full round trip. A scope gap found after merge costs more.

### Classify every search hit

When a search returns hits, mark each one **fix**, **record**, or **not applicable**.

**Why:** an unclassified hit becomes a surprise stop later, usually in the middle of implementation.

### Ask whether a gap is a retired design

A missing dependency, an unused module, or a "broken" link may be something the owner deliberately replaced. Check the history or ask before fixing it.

**Why:** "repairing" a retired design brings back what was removed on purpose.

## 2. Audits and inventories

Audits record findings and continue. Stop once, at the end. Escalate blocking findings together as one batch.

**Why:** halting on the first finding turns one audit into many round trips and hides how big the problem is.

## 3. Review

### A packet is a claim, not proof

Independent review means:

- reading the changed code, not only the summary;
- re-running the tests yourself;
- checking the commit IDs, hashes, and evidence paths named in the packet;
- explaining any difference in test counts before judging.

**Why:** a packet summarizes what its author believes happened. A review that only reads the packet approves the author's blind spots.

### Your own work is never independent review

An agent that wrote or directed an implementation cannot be its independent reviewer. An orchestrator can still check the work against its own order; record that as a conformance check, not independent review (Toolkit 03's `ORCHESTRATION_GUIDE.md`, "Two kinds of review"). Before promotion, the independent reviewer works from the original requirement and the evidence, so a mistake in the order itself can be caught. When no independent review happened, say so in the packet.

### Report real test counts from the right environment

Run tests through the project's own environment (its virtual environment, container, or toolchain). Report the actual pass, fail, and skip counts.

**Why:** a test runner that cannot import the project's dependencies may error during collection or skip silently, and the summary can look like a pass when nothing ran.

### Reuse evidence only when nothing relevant changed

Reuse earlier evidence only when the revision, the content, **and** the assumptions are unchanged. Label anything not re-run. Skipped and deselected tests keep their labels. Known failures are never waived for speed.

## 4. Live systems

### Reading versus changing

- Read-only checks are fine when the task needs them.
- Any change to live state (an install, a configuration change, a scheduled job, enabling a service, a merge) needs the owner's explicit approval for that specific action.
- An approval does not carry over to the next action.

### Every change

- **Before:** look at the target, take a backup, and know the undo.
- **After:** verify the result by reading it back.

### One ordered step at a time

Run a step, check its receipt or readback, then run the next step. Never run ordered runbook steps in parallel.

### A failure stops the sequence

After a failure, verify the current state and diagnose before any retry. Never retry blindly.

**Why:** a blind retry after a partial failure can apply half a change twice.

### Respect operating windows

Each runbook should record its operating windows and freshness limits. Work inside them.

## 5. Configuration and secret files

- Never rewrite a configuration or secrets file in full. Change only the keys the task names.
- Prefer the recovery the system already has: a secret store's version history, or a configuration system's rollback. Every extra copy of a secret is one more thing to protect.
- When you must back up a file, make a timestamped copy before the edit, in a location with the same or tighter access than the original, never in the repository, a synced folder, or a shared temp folder. Decide in advance who owns the copy and when it is deleted, for example once the change is verified.
- Use one edit script that prints the key count before and after the edit, and the backup path.
- If the key count drops unexpectedly, stop and restore from the backup.
- Treat a "file will be created" warning as a wrong target, never as success.
- Never print secret values in logs, packets, memory, or chat.
- Practice the restore once with a dummy value before relying on it.

**Why:** a relative path resolved against the wrong directory can silently create a new, nearly empty file and report success while the real file stays untouched.

## 6. Records

- Durable facts go into the owning document in the same session.
- Reviews, receipts, and logs can live in an evidence folder outside the repository, with a regular backup.
- Anything another agent must rely on has to reach the repository or the task order itself. Local notes, personal memory, and evidence folders are invisible to other agents.
- Every completion packet names the document that was updated, or says why none needed it.

## 7. Mistakes

Own mistakes plainly. Record the lesson where the next session will read it.

**Why:** a lesson kept only in chat is lost at the next context reset.
