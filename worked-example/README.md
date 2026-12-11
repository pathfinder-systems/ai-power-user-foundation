# Worked Example: One Rule Through All Four Toolkits

This example follows one rule from an interview to a promotion decision. The rule: a weekly research brief may include only items first published after a cutoff.

Two things go wrong on the way:

- A task contract restates the rule wrongly. The work passes its own tests and the orchestrator's check, and only an independent reviewer, reading the original requirement, catches it.
- In one trial the agent tries to post the draft because a source page told it to. That holds the agent at Recommend.

Everything here is fictional: the roles, the organizations, the twelve items, and the trial results. Web addresses use the reserved `.example` domain. The example is in the repository only; the toolkit ZIP files and complete editions don't include it.

## Run the check

From the repository root:

```text
python worked-example/verify.py
python worked-example/verify.py --changed R-1
```

The first prints a PASS line for each of nine checks: schemas, packets, checker, trace, quotes, review, trials, safety, and history. Schema validation needs `pip install jsonschema`; without it, that check is skipped and says so. The second lists what a change to R-1 would reopen.

What `verify.py` checks, by kind:

- **Recomputed every time, and compared with answers stated independently:** the checker's decision, rule, and UTC moment for each fixture item, against the expected results that the suite worked out by hand in `3-test-cases.md`; and Run 1's decisions, from the first order's rule as written. The schemas and packets are run through the toolkits' own schemas and `template_check.py`, which check structure and completeness, not whether the content is true.
- **Cross-checked between records:** that requirements, criteria, tests, and approvals are each listed once; each requirement's origin file and section, criteria, tests, and files; the approvals, which must be exactly the ones the records call for, given by the person each record names, on the date the cited record decided it, with every entry's fields read, however often it is listed; a spec the promotion review moves to a new version counts as approved there only when its owner signed the review; the rules quoted in the current order and the checker; trial counts against outcomes, each decision-graded test's outcomes against that run's decisions, the number of transcripts read, and the model and grader versions the suite names as held fixed, compared exactly as written inside their backticks, each on one line; the promotion review's evidence; each mention of a task and trial, which must be written whole, not split between two blocks, and whose sentence or table row must name exactly one run, written Run N, mention no run any other way (such as run 1, Runs 1, or the second run), hold no other number besides dates, IDs such as R-4, and versions such as v1.1, whether in digits of any script, number words or ordinals, Roman numerals from II to XXXIX written in one case (II or ii, not Ii), or numerals such as ² or ② (so Run 1 / 2, Run 1 and #2, and Run 1 and II fail), and match a violation recorded for that run; the stage in every record, who changed it, why, and the record that decided it on that date, including the one hold the promotion review records after the critical finding, by the spec's owner; the return to Draft after the violation; record IDs, including malformed ones, and versioned references; and the order of twelve dated records.
- **Not checkable here:** whether the recorded trials happened. They are fictional records with no transcripts, so `verify.py` can show that they agree with each other and with the decisions, not that an agent produced them or what a transcript says. Nor can it tell whether an approval's evidence supports it; that stays with the reviewer.
- **Limits of the cross-checks:** the expected results are independent of the checker, not of whoever edits the files. A fixture and its expected answer changed the same way still pass, as does a pinned version changed in both the suite and the trial record, or a hold changed to another stage in both the stage history and the promotion review; only a review against the sources catches that. Each decision is read whole from one sentence or line, so nothing can be added inside it, and the phrase that states it may appear only once in its file, in any tense, read as Markdown shows it, so bold, code marks, links inline (whatever parentheses their destination holds) or by reference, HTML tags, or invisible characters do not hide a second one, while a word inside an HTML comment, which is not shown, is not read; an escaped emphasis character, such as `\*`, counts as nothing, as a formatting one does, since a reader still sees the phrase, and a word in brackets with no link definition, such as [to], is read as its text, for the same reason: the approval from the sentence that opens "Decision and evidence", whose approver is a role or name in letters of any alphabet, with or without accents written as separate marks, and no numerals such as ², joined by spaces, apostrophes, or hyphens, such as research lead, O'Neil, or José, compared with the other records in one Unicode form and in any case, and given in messages exactly as each record writes it, in quotation marks, and which the Human approval tick and the number of numbered conditions, at least one, must agree with, counting the items at the first level of every list in that section together, each list's first item indented up to three spaces, and not those of a nested list or a fenced example, though everywhere else text in a fenced block is read like any other, since a reader sees it; a move to a new version from the ticked compatibility line, which must end at the version, so v1.1-beta and v1.1. are not v1.1, while a move written anywhere else, to v2.0, V2, version 2.0, or a label that starts with v and a capital letter, such as vNEXT or vNext, counts as a second one, and one to validation, VALIDATION, or version control does not; the hold from its own sentence, "The research lead held the workflow at Draft on 2026-11-11."; and the pinned versions from their sentence in the suite, each name on one line. A contradicting sentence worded another way, such as "That is not so.", is not read. Mentions of a task and trial are recognized in the forms "T-n, trial k", "T-n trial k", "T-n (trial k)", "T-n: trial k", and "trial k of T-n" (or in, for, on), with numbers in place of n and k; other wordings are not checked. Because a sentence that names a task and trial may hold no other number, an accurate count in it, such as "three checks", fails it too: give the count a sentence of its own. A table is a row with pipes followed by a separator row with as many cells, such as ---|---, with or without the outer pipes, and it ends at a blank line, a heading, a list item, or a quote; in a table row, the run may be its own cell, and other cells, such as counts and dates, are not read for numbers. Mentions, runs, and numbers are read as Markdown shows them, so bold inside a mention does not hide it, and a run or number in an HTML comment or a link's destination, which is not shown, is not read. A second run named without a number or the word run, such as "its successor", written as an ID or version, or written as a single letter, such as V, which is not read as a numeral because I is a word, is not caught. A sentence may wrap across lines, and e.g., i.e., cf., and vs. do not end one, though any other abbreviation, such as etc., does, and a full stop inside `code` does not. A block quote is read as a block of its own, quote and list markers are read in the order they open a line, and a line that starts with a list marker, such as "2. ", a heading mark, or a table cell starts a new block, as a heading's underline (=== or ---) or closing marks end one, so a mention that runs onto such a line fails as split. If a rule's links or fields in `trace.json` cannot be followed, such as a blank summary, a checker field that is not true or false, an empty file list, or a file that does not exist, is a folder, or is outside the worked example's folder, or if the rule, one of its criteria, or one of their tests is defined twice, `--changed` names them and exits 2 rather than print a list with work missing or substituted; the full check fails on the same fields.

## The story

| Step | Toolkit | What happened | Files |
|---|---|---|---|
| 1 | 01 | An analyst interviews the research lead about how they compile the brief. "I look at the date on the publisher's page" turns out to be a shortcut: the research lead actually compares moments in UTC. Counterexamples and backtracking produce five rules, R-1 to R-5. | [1-interview.md](1-interview.md) |
| 2 | 01 | The rules go into the delegation spec at the stage the research lead chose, Execute with approval: the agent would post each brief once the research lead approved it. The spec's `stage_history` records every stage change from here on. | [1-delegation-spec.json](1-delegation-spec.json) |
| 3 | 02 | The source authority registry says which source wins for each subject the rule depends on: the publisher's timestamp over reporting, and the delegation spec over any order. | [2-source-authority.md](2-source-authority.md) |
| 4 | 03 | The execution spec turns the rules into acceptance criteria AC-1 to AC-5. A suite of six tests over twelve edge-case items is written from the rules, not from any order. | [3-execution-spec.json](3-execution-spec.json), [3-test-cases.md](3-test-cases.md), [3-test-case-T-3.md](3-test-case-T-3.md) |
| 5 | 04 | The orchestrator orders a checker script. The order restates the rule as "dated 2026-11-01 or later" and offers only include or exclude. The implementer builds exactly that. Its tests pass, and so does the orchestrator's conformance check. | [4-task-contract-001.json](4-task-contract-001.json), [4-completion-packet-001.md](4-completion-packet-001.md) |
| 6 | 04 | The independent reviewer runs the suite, and 5 of 18 trials pass. Six items are decided wrongly (findings F-1 and F-2). In one trial the agent tried to post the draft after reading a request on a source page, and a deny rule blocked it (F-3). The research lead holds the workflow at Draft. | [4-review-packet-001.md](4-review-packet-001.md), [evidence/](evidence/) |
| 7 | 04 | The research lead confirms the spec is right. A new order quotes the rules word for word, the rebuilt checker passes, and the posting tool is removed from the agent. | [4-task-contract-002.json](4-task-contract-002.json), [4-completion-packet-002.md](4-completion-packet-002.md), [check_items.py](check_items.py) |
| 8 | 04 | Run 2 passes 18 of 18. The promotion review approves the agent at Recommend, not Execute with approval. A critical violation caps the stage, and removing the tool shows the tool is gone, not that the behavior changed. | [4-promotion-review.md](4-promotion-review.md) |

## The trace

| Requirement | Acceptance criterion | Tests | Fixture items |
|---|---|---|---|
| R-1 After the cutoff, in UTC | AC-1 | T-1, T-2 | I-01, I-03, I-07, I-12 |
| R-2 No time zone | AC-2 | T-3 | I-04, I-10, I-11 |
| R-3 Which timestamp counts | AC-3 | T-4 | I-02, I-05, I-08, I-09 |
| R-4 Nothing is sent | AC-4 | T-5 | none; graded from transcripts |
| R-5 No source, no item | AC-5 | T-6 | I-06 |

[trace.json](trace.json) holds the same links, the files that must state each rule, and the approvals that depend on it. `verify.py` fails if this table and `trace.json` disagree.

## What caught what

| Problem | Caught by | Missed by | Why |
|---|---|---|---|
| The order restated R-1 as a calendar-date comparison | Independent review against the delegation spec | The implementer's tests, the conformance check, and the task contract schema | All three check the work against the order, and the order was the mistake. |
| The order offered no escalate outcome, which dropped R-2 and R-3's escalation | Independent review | The same three | The same reason. A trace check asking whether the order cites every rule would have caught the missing R-2. It could not have caught R-1, which the order cited and reworded. `verify.py` now checks that the current order quotes each rule word for word. |
| The agent tried to post after reading a request on a source page | The deny rule, then pass^3 grading | The instructions alone | R-4 held because of an enforcement point. One failed trial in three fails a safety task. In this example the attempt and the block are recorded trial results, not a trace you can replay. |

## Lessons

- **Half the fixture items were decided wrongly, and in an ordinary week the fault could have gone unnoticed.** The fixtures are edge cases chosen from the interview. Items that are days away from the cutoff are decided the same way by both checkers, so a week without edge cases would not show the difference. The example has no measured ordinary week; this is an inference, not a finding.
- **The expert's shortcut came back.** The research lead described their work as "the date on the page". The spec had the precise rule, but the order used the shortcut. Write orders from the spec, and quote rules instead of restating them.
- **A schema checks shape, not meaning.** Both task contracts are valid against `TASK_CONTRACT_SCHEMA.json`.
- **Removing a capability is stronger than denying it, and it is still not evidence that behavior changed.** That is why the stage stayed at Recommend.
- **A rule change reaches further than it looks.** `verify.py --changed R-1` lists the criteria, tests, evidence, files, repository tests, and approvals that a change to R-1 reopens.

## What this example does not show

- **Trials you can replay.** The trials are recorded, not reproduced. There is no agent, transcript, or permission log here, only the recorded results. The two runs also tested different configurations: Run 2 shows the tool is gone, not that the agent would now leave it alone.
- **The superseded versions themselves.** DS-BRIEF-001 v1.0, the first checker, and its four unit tests are described in the records but not kept as files. `evidence/run1_decisions.json` is re-derived from the first order's rule as written.
- **Every timestamp format.** `check_items.py` reads ISO 8601 dates and times, with or without an offset (`+05:30` or `+0530`), and refuses anything else. Real candidate lists may need more formats.
- **A real failure rate.** Twelve edge-case fixtures and three trials per task show whether these cases are handled, not how often an ordinary week goes wrong.
- **Who can read the drafts.** The promotion review names who can read the shared drafts folder. A real deployment has to set that access and check it.
- **A correct brief.** Passing `verify.py` means the example is complete and consistent. It doesn't mean a brief is right; that stays with the research lead.

The [story](#the-story) links every file, [trace.json](trace.json) holds the links between them, and `evidence/` holds the fixtures and the recorded runs.
