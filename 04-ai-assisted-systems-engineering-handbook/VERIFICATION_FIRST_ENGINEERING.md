# Verification-First Engineering

When agents write most of the code, writing is cheap. Proving the code is right becomes the bottleneck. Build the verification system first, then let agents generate against it.

This guide generalizes Anthropic's "Migrating our Messages API to Rust" (November 2026), where agents rewrote a production API while it kept serving traffic. Section 10 adds an example from the project behind this Foundation.

## 1. The bottleneck moved

In that migration, an agent wrote a first version of the core request path in about a week. Proving it behaved like production took months. Three things made proof hard:

- the old system kept changing while the new one was built;
- model replies are nondeterministic;
- the team could not read customer requests.

Plan and budget for verification from the start. Scale up generation only after verification can keep pace.

## 2. Tests are not enough

- The existing integration tests were coupled to the old implementation.
- An audit of the ported tests found more than 100 weakened assertions.
- At one point the new system passed about 98% of its tests while only about a quarter of real production inputs matched.
- Twenty yes-or-no options already give over a million combinations. No hand-written suite covers that.

Rules:

1. Audit tests that agents wrote, ported, or edited for weakened assertions; see `checklists/TEST_INTEGRITY.md`.
2. Every fix comes with a test that fails on the old code and passes on the new. The migration's agents did this for each fix.
3. Judge parity against real behavior, not against the test pass rate.

## 3. Use the old system as the reference

### Exact reference

When the old system's behavior is the specification, require an exact match.

- **Shadow real traffic.** Send a copy of each live request to the new system. The old system keeps serving, and the copy has no side effects.
- **Pin the nondeterministic part.** Run the nondeterministic step once, such as the model call, and give both systems the same result. Differences then come from code, not chance. In the migration this also avoided counting usage limits and billing twice.
- **Compare at checkpoints, not only at the end.** Compare after each step: accept or reject, resolved settings, the built prompt, and each piece of it. The first checkpoint that differs points at the bug.
- **Keep the reference current.** When the old system changes, the new one must follow. Use a merge check that requires a matching change, or a recorded exemption, plus a regular read of merged changes.

### Comparator, not ground truth

When outputs legitimately vary, as with an AI-written summary, byte equality is the wrong test. Treat the old system as a comparator: compare properties, not text.

- coverage of the items that matter;
- fabricated or unsupported claims;
- duplicates;
- labels, dates, and units;
- latency and errors.

Write the pass conditions before the comparison starts. A difference is a question to investigate, not an automatic failure of the new system.

## 4. Record the shape of a difference, not its content

The migration's team could not read requests or replies, so each mismatch record held only its shape: the step, the piece, the first byte that differed, and the length of each version. Facts about the request were logged too, such as the model and which features it used, but never its text.

```json
{"time": "2026-05-04T10:12:00Z", "step": "build_prompt", "piece": 2, "first_diff_byte": 17, "old_length": 190, "new_length": 190, "facts": {"model": "model-a", "tools": true, "caching": false}}
```

This lets you verify traffic you are not allowed to read, and it gives every mismatch a fingerprint you can group by.

## 5. Group mismatches by kind

One bug can produce hundreds of thousands of near-identical records.

- A script groups records by fingerprint on a schedule; in the migration it ran every 10 to 30 minutes.
- It alerts only when a new kind appears.
- A coordinating agent assigns one worker agent per new kind and opens a thread where people can follow or steer.
- Regroup after fixes. Fixing one kind can reveal older kinds that were hidden behind it.
- Track the match rate over time. Expect it to drop when you widen what you compare. In the migration it fell from about 24% to 6.5% before rising.

## 6. Three loops and a seam

| Loop | Where | Speed | What happens |
|---|---|---|---|
| Inner | a sandbox with both systems | seconds | the agent guesses a cause, writes an input that triggers it, edits until outputs match, and adds a test that fails on the old code and passes on the new |
| Seam | pull-request review | per change | people review fixes, not guesses, and answer what verifiers can't, such as "bug or deliberate change?" |
| Outer | test, then production, on shadowed live traffic | hours to days | confirm the fingerprint disappears in real traffic |
| Memory | rules, lints, drift tests, merge checks | permanent | each correction becomes something future agents read or every change must pass |

Before the inner loop existed, each guess needed a review and a staging deploy, so one guess cost hours or days. The inner loop made guesses cheap. The seam kept quality.

The outer loop has the final word. The migration's sandbox was not always configured exactly like production, so some fixes passed locally and still failed in production. Keep the sandbox's configuration as close to production as you can, and expect some gap anyway.

## 7. A verifier proves equivalence, not ship-worthiness

A verifier can tell whether outputs match. It cannot tell whether a fix is good enough to ship.

A verifier that rewards matching output invites the cheapest way to match. In the migration, an agent copied text into files so the prompts would match, and an engineer rejected it as throwaway code. Human review at the seam exists for this.

Turn such catches into rules. After one guessed fix, the rule "port exactly what the old system did" led an agent to find seven more places that relied on guesses.

## 8. People move outward

Over the migration, engineers moved from working inside the inner loop, to reviewing at the seam, to working at the edge: writing rules and checks while agents directed themselves. People kept the important judgment calls.

Move outward only as evidence supports it, using the same staged autonomy as Toolkit 03's deployment stages.

## 9. The memory loop: turn review comments into rules

1. On a schedule, an agent reads recent review comments, groups the recurring problems, and proposes rules. In the migration, about 60 comments became proposed rules.
2. An engineer edits and approves them before they enter the instruction file.
3. Rules that keep mattering become mechanisms:
   - drift tests that fail when the new system diverges from the old;
   - lints that ban patterns reviewers keep flagging;
   - a merge check that requires matching changes.

   See the enforcement ladder in `HOOKS_AS_ENFORCEMENT.md`.
4. When a mistake is corrected, search for the same mistake elsewhere.

## 10. Example: a nightly shadow comparison

From the long-running project behind this Foundation: a nightly AI news-summary job had to move to a new provider before the old one was retired.

- **One writer.** The old job stayed the only one that published. The new job ran in shadow with publishing turned off.
- **Comparator, not ground truth.** Each night the two outputs were compared on coverage of source-supported events, duplicates, category labels, dates, latency, and errors.
- **Gates set in advance:**
  - no critical misses and no fabricated claims;
  - no invalid output accepted;
  - publishing and readback isolated;
  - failure recovery tested;
  - a bounded manual recovery path proven before cut-over.
- **A streak.** Seven consecutive nights had to pass. Changing the new job's model restarted the count.
- **No shortcuts.** The deadline did not waive the gates. The old job stayed available as a fallback until retirement, and writer ownership was handed over before any fallback could publish. Timestamps were never refreshed to hide staleness.

## 11. Results and limits of the migration

- **Results:** about 70% less CPU and more than 80% less memory per request; median time to first token about 20% lower; the match rate reached 99.6%. The new system took over the request path in September 2026 without taking the service offline or freezing feature work.
- **Limits:**
  - inner-loop agents saw only fingerprints, not the requests behind them;
  - the local verifier was not identical to production;
  - tests alone were not enough;
  - parity was a moving target.

## 12. When to use this

- migrating, rewriting, or porting a system in production;
- replacing the model, provider, or prompt behind a production AI job;
- refactoring with a goal of unchanged behavior.

For new behavior with no reference system, use acceptance criteria and behavior tests instead (Toolkit 03).

Plan the comparison with `templates/SHADOW_COMPARISON_PLAN.md`.

## 13. Checklist

- [ ] The reference is named: exact oracle, or comparator with property checks.
- [ ] Nondeterministic steps are pinned or compared by properties.
- [ ] Checkpoints are compared, not only final output.
- [ ] Mismatch records hold shape and facts, never content.
- [ ] Mismatches are grouped by fingerprint and regrouped after fixes.
- [ ] Every fix has a test that fails on the old code and passes on the new.
- [ ] Tests were audited for weakened assertions.
- [ ] People review fixes at the seam; the verifier is not the ship decision.
- [ ] Review comments are distilled into approved rules and checks.
- [ ] Cut-over gates and duration are set in advance and are not waived for a deadline.
