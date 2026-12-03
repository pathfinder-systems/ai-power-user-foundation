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
