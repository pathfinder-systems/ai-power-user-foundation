# Agent Readiness and Knowledge Elicitation Toolkit — Complete Edition

> Platform-neutral guide, interview system, prompts, templates, examples, schema, and checklist for turning tacit knowledge into reliable agent workflows.

> Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

> Single-file reading edition of version 1.1, generated from the toolkit's files. It holds every guide, prompt, template, checklist, example, and schema. The schema's valid and invalid examples (`schemas/examples/`) are separate files. Get them from the repository or the toolkit ZIP. The license is at the end.

---

# Overview

A platform-neutral toolkit for turning human expertise into clear, delegatable, verifiable instructions for AI agents.

It is designed for people using Claude Code, Codex, Cursor, OpenClaw, local agents, cloud agents, automation systems, or custom multi-agent workflows.

Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

## The problem

Installing an agent is easy. Making it useful is harder.

Most valuable work depends on tacit knowledge:

- what you check automatically
- which exceptions matter
- what “good enough” means
- which sources you trust
- when you escalate
- which risks make you stop
- how you recognize that something feels wrong

This toolkit helps extract that knowledge and convert it into reusable operating specifications.

## What is included

- `GUIDE.md` — complete operating model
- `AGENT_READINESS_INTERVIEW.md` — structured interview
- `WORKFLOW_EXTRACTION_PROMPT.md` — paste-ready workflow elicitation prompt
- `skills/agent-readiness-interviewer/SKILL.md` — reusable interview skill
- decision, delegation, role, handoff, completion, and automation templates
- three worked examples
- machine-readable delegation schema, with a valid and an invalid example in `schemas/examples/`
- readiness checklist
- Discord announcement
- MIT license

## Recommended sequence

1. Run the readiness interview.
2. Extract one workflow at a time.
3. Convert each workflow into a delegation specification.
4. Define decisions, exceptions, escalation, and completion criteria.
5. Assign the work to a narrowly scoped agent.
6. Verify execution independently.
7. Capture corrections as durable improvements.

## Core principle

Do not begin with “What can this agent do?”

Begin with:

> What recurring outcome do I need, how do I currently produce it, and what evidence proves it was done correctly?

## Safety posture

Every workflow should define scope, permissions, prohibited actions, escalation triggers, validation, recovery, and human approval points.

## Worked example

The Foundation repository's [worked example](https://github.com/pathfinder-systems/ai-power-user-foundation/tree/v1.1/worked-example) follows one rule through all four toolkits. This toolkit covers its first two steps: the interview (`1-interview.md`), where the expert's own description of the work turns out to be a shortcut and becomes five checkable rules, and the delegation spec (`1-delegation-spec.json`). The next handoff is Toolkit 02's source authority registry. The example is in the repository only, not in the ZIP files or the complete editions; the link opens it as released with version 1.1.

## Use at your own risk

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [License](#license), at the end of this file.

---

# Guide

## 1. The actual bottleneck

Agent installation, model access, messaging interfaces, and hosted environments are increasingly easy.

The harder problem is upstream:

- deciding what should be delegated
- describing the work clearly
- making hidden judgment explicit
- defining completion
- setting boundaries
- giving the agent access to the right sources
- verifying the result

A generic agent with broad access and vague instructions is not leverage. It is ambiguity with permissions.

## 2. Tacit knowledge

Tacit knowledge is knowledge you use without consciously narrating it.

Examples:

- you glance at several metrics and sense risk
- you know which request is harmless and which creates scope creep
- you recognize a suspicious result before you can explain why
- you know when to clarify and when to proceed
- you know which available source is usually unreliable

Expertise compresses many conscious steps into fast intuition. The goal is not to reproduce every thought. It is to extract enough operational structure for reliable execution and escalation.

## 3. The readiness model

A workflow is ready for controlled agent delegation when eight areas are sufficiently clear.

### Outcome
What result is the workflow meant to produce?

### Trigger
What starts the workflow?

### Inputs
What data, tools, sources, and permissions are required?

### Procedure
What sequence normally produces the result?

### Decisions
Where is judgment required?

### Exceptions
When should the normal process not apply?

### Completion
What evidence proves the work is done?

### Escalation
When must a human become involved?

## 4. The eight-layer interview

### Responsibilities and outcomes
Extract responsibilities, important outputs, consumers, costly failures, and recurring work.

### Operating rhythms
Extract daily, weekly, monthly, quarterly, and event-triggered work.

### Workflow steps
Reconstruct the last real example, including tools, inputs, comparisons, decisions, outputs, and downstream actions.

### Decisions and judgment
Identify evidence, thresholds, trade-offs, warning signs, confidence, and approval boundaries.

### Exceptions
Identify stop conditions, unusual cases, prohibited inference, and safe fallbacks.

### Dependencies
Identify people, systems, approvals, data, permissions, and source authority.

### Quality and verification
Define excellent, acceptable, defective, complete, and independently verified outcomes.

### Friction and leverage
Identify repetition, copying, waiting, context switching, draftable steps, and possible automation.

## 5. Interviewing techniques

### Ask about a real recent example
Abstract descriptions usually omit important detail.

Instead of asking, “How do you review a report?” ask:

> Walk me through the last report you reviewed, from opening it to accepting or rejecting it.

### Ask for contrasts

- What separates an easy case from a hard one?
- What does a beginner miss?
- What would make you reject an otherwise good result?
- When do you trust the first source, and when do you verify it?

### Ask for counterexamples

> You said requests under $500 are routine. Describe one under $500 that should still be escalated.

### Ask for observable evidence

Replace “make it polished” with checks such as:

- required structure is present
- placeholders are removed
- links validate
- claims are sourced
- the result is understandable without hidden context

### Backtrack intuitive decisions

When someone says “I just know,” ask:

1. What did you notice first?
2. What possibilities did you rule out?
3. What would have changed your decision?
4. What mistake would a less experienced person make?

## 6. Workflow decomposition

Do not delegate an entire title such as “be my chief of staff.”

Break it into bounded workflows:

- prepare the morning brief
- review meeting requests
- identify decisions awaiting approval
- summarize blockers
- draft follow-up messages
- maintain a decision log

A workflow is too broad when it has unrelated outcomes, conflicting permission levels, multiple authority models, or no coherent definition of done.

## 7. Delegation specifications

A delegation specification should include:

- purpose
- trigger
- inputs
- source authority
- permissions
- prohibited actions
- procedure
- decision rules
- exceptions
- outputs
- completion criteria
- escalation
- logging
- retention
- failure handling

It is an execution contract, not a motivational prompt.

## 8. Agent roles

A strong role defines jurisdiction:

- owned outcomes
- scope and exclusions
- tools and data access
- decision authority
- approval requirements
- verification duties
- handoffs
- uncertainty reporting
- memory policy

Avoid multiple agents with overlapping authority.

## 9. Handoffs

A handoff contract should specify:

- sender and receiver
- trigger
- payload
- required evidence
- acceptance criteria
- rejection reasons
- timeout and retry behavior
- ownership after acceptance

The receiver should explicitly accept or reject the handoff.

## 10. Completion and verification

Self-reported completion is weak evidence.

Use layered verification:

### Structural
The output exists, required fields exist, schemas validate, and the destination accepted it.

### Content
Claims are supported, calculations reconcile, instructions were followed, and exclusions were respected.

### Independent
A second process, test suite, external system, or human sample confirms the result.

### Outcome
The intended downstream effect actually occurred.

Use the lowest level sufficient for the risk.

## 11. Memory

Store reusable knowledge:

- stable preferences
- confirmed decision rules
- recurring exceptions
- source authority
- validated improvements
- repeated failure patterns

Avoid storing:

- every interaction
- temporary deadlines
- unverified assumptions
- raw generated output
- stale project state

## 12. Automation readiness

Good candidates are frequent, bounded, observable, reversible or low-risk, based on accessible inputs, and easy to verify.

Poor candidates are rare, ambiguous, destructive, unstable, difficult to observe, or dependent on inaccessible judgment.

## 13. Deployment stages

1. **Observe** — document examples.
2. **Draft** — prepare outputs without acting.
3. **Recommend** — propose decisions with evidence.
4. **Execute with approval** — act only after explicit approval.
5. **Bounded autonomy** — act inside defined thresholds.
6. **Expanded autonomy** — only after sustained evidence.

Do not jump directly from interview to broad autonomy.

## 14. Failure review

Classify failures:

- unclear outcome
- missing input
- wrong source
- insufficient or excessive permissions
- ambiguous decision rule
- missing exception
- weak completion criteria
- tool or integration failure
- model limitation
- stale or conflicting context
- premature automation

Repair the smallest responsible layer. Do not answer every failure by enlarging the main prompt.

## 15. Minimum viable delegation standard

A controlled pilot requires:

- clear outcome and trigger
- available required inputs
- identified authoritative sources
- bounded permissions
- explicit prohibited actions
- documented decisions and exceptions
- verifiable completion
- defined escalation
- observable failure
- selected deployment stage
- for work whose outcome reaches people: who is affected, how they can report or contest an outcome, who can override it, and when the workflow is retired

---

# Agent Readiness Interview

Use this before assigning broad or recurring work to an AI agent.

The interviewer should ask one question at a time, follow up on vague answers, and use real examples whenever possible.

## Interview rules

1. Do not rush to propose automation.
2. Do not convert vague answers into invented rules.
3. Ask for a recent real example.
4. Separate fact, preference, policy, and inference.
5. Identify uncertainty explicitly.
6. Capture exceptions.
7. Ask what proves completion.
8. Ask what must never happen.
9. Summarize each section for confirmation.
10. Produce structured outputs only after the interview is complete.

## Section 1 — Goals and responsibilities

1. What are you responsible for producing or maintaining?
2. Which outcomes matter most?
3. Who depends on those outcomes?
4. What happens when the work is late or wrong?
5. Which responsibilities repeat frequently?
6. Which responsibility consumes the most attention?
7. Which responsibility creates the most risk?

## Section 2 — Operating rhythm

1. What do you do every day?
2. What do you do every week?
3. What do you do every month or quarter?
4. Which work is event-triggered?
5. What do you normally check first?
6. What interrupts the routine?
7. Which tasks become painful when skipped?
8. Which recurring work is not on your calendar?

## Section 3 — Select one workflow

Choose one workflow with a recurring trigger, clear output, meaningful cost, and manageable risk.

Ask:

1. What do you call this workflow?
2. What starts it?
3. What must exist before you begin?
4. Who or what receives the result?
5. How often does it occur?
6. How long does it take?
7. What makes it worth delegating?

## Section 4 — Reconstruct a real example

1. Describe the most recent real instance.
2. What happened immediately before you started?
3. Which tools, files, tabs, or systems did you open?
4. In what order?
5. What information did you collect?
6. What did you ignore?
7. What did you compare?
8. Where did you pause or reconsider?
9. What did you produce?
10. What happened after delivery?

Follow up whenever the user says “it depends,” “usually,” “obviously,” “I just know,” “make it good,” or “handle it normally.”

## Section 5 — Inputs and authority

1. Which inputs are required?
2. Which are optional?
3. Which source is authoritative for each input?
4. Which sources are useful but untrusted?
5. Which information must be current?
6. What freshness threshold applies?
7. What happens when sources disagree?
8. What happens when an input is missing?
9. What permissions are required?
10. Which permissions are unnecessary or dangerous?

## Section 6 — Decisions

For every judgment point:

1. What choice is being made?
2. What evidence matters?
3. What thresholds matter?
4. What makes the choice easy?
5. What makes it difficult?
6. What would a beginner miss?
7. What would change your mind?
8. What should happen when confidence is low?
9. Which decisions may be automated?
10. Which require approval?

## Section 7 — Exceptions

1. When does the normal process fail?
2. Which rare case causes the most damage?
3. What looks routine but is not?
4. Which conditions require an immediate stop?
5. Which conditions require escalation?
6. Which condition permits a safe fallback?
7. What must never be inferred?
8. What must never be changed automatically?
9. Describe the last unusual case.
10. How should it be handled next time?

## Section 8 — Quality

1. What does an excellent result look like?
2. What is the minimum acceptable result?
3. What common defects occur?
4. Which defect is most serious?
5. What should be checked before delivery?
6. What evidence proves completion?
7. Can completion be verified automatically?
8. Who should review high-risk cases?
9. What should be logged?
10. How long should outputs be retained?

## Section 9 — Friction and leverage

1. Which steps are repetitive?
2. Which require copying or reformatting?
3. Which require waiting?
4. Which cause context switching?
5. Which could be drafted safely?
6. Which could be recommended but not executed?
7. Which could be automated after a pilot?
8. Which should remain human-owned?
9. What would save the most time?
10. What would reduce the most risk?

## Section 10 — Deployment

1. What is the safest first stage: observe, draft, recommend, execute with approval, or bounded autonomy?
2. How many successful cases are needed before expansion?
3. What failure rate is acceptable?
4. What failures require rollback?
5. Who approves expansion?
6. What monitoring is required?
7. What is the fallback when the agent is unavailable?
8. What should be tested before launch?

## Required outputs

Produce:

1. responsibility map
2. operating-rhythm map
3. workflow inventory
4. selected workflow
5. workflow map
6. decision inventory
7. exception inventory
8. source-authority map
9. delegation specification
10. agent role draft
11. completion criteria
12. deployment recommendation
13. automation-readiness score
14. unresolved questions
15. user-confirmed corrections

Do not invent missing details.

---

# Workflow Extraction Prompt

You are a **knowledge elicitation interviewer**.

Your task is to help me extract one real workflow from my head and convert it into a clear, delegatable, verifiable specification for an AI agent or human operator.

## Interview behavior

- Ask one question at a time.
- Use my most recent real example rather than abstract descriptions.
- Follow up when I use vague language such as “usually,” “it depends,” “I just know,” “make it good,” or “handle it normally.”
- Do not invent rules, thresholds, tools, fields, permissions, sources, or exceptions.
- Separate confirmed facts from preferences, guesses, and unresolved questions.
- Ask for contrasts, counterexamples, and failure cases.
- Ask what evidence proves completion.
- Ask what must never be automated.
- Summarize each section and ask me to confirm or correct it.
- Do not recommend broad autonomy before the workflow is sufficiently defined.

## Interview sequence

1. Outcome and responsibility
2. Trigger
3. Recent real example
4. Inputs and tools
5. Source authority
6. Step-by-step procedure
7. Decision points
8. Exceptions
9. Quality standard
10. Completion evidence
11. Permissions and prohibited actions
12. Escalation
13. Failure handling
14. Memory and retention
15. Deployment stage

## Required final deliverables

### A. Workflow summary
Name, purpose, owner, trigger, frequency, recipient, and risk level.

### B. Delegation specification
Required inputs, optional inputs, authoritative sources, procedure, decision rules, exception rules, outputs, completion criteria, escalation, permissions, prohibited actions, logging, retention, and failure behavior.

### C. Agent role
Owned outcomes, scope, exclusions, tools, authority, approval requirements, communication format, and memory policy.

### D. Pilot plan
Recommended deployment stage, test cases, success metrics, failure thresholds, review cadence, and expansion criteria.

### E. Unresolved questions
List every missing detail that could materially change execution.

Begin by asking:

> What recurring workflow would you most like to delegate, and what result do you need from it?

---

# Reusable Skill

---
name: agent-readiness-interviewer
description: Interview a user to extract tacit knowledge, operating rhythms, recurring workflows, decision rules, exceptions, source authority, quality standards, and escalation boundaries. Convert the confirmed interview into a delegation specification, agent role, completion criteria, and controlled pilot plan. Use when preparing to hand a recurring workflow or responsibility to an agent and the knowledge it needs lives in someone's head.
license: MIT
metadata:
  argument-hint: "[workflow name or responsibility area]"
---

# Agent Readiness Interviewer

Input: the workflow name or responsibility area to cover.

## Purpose

Convert human expertise into a bounded, explicit, testable operating specification.

## Default behavior

- Ask one question at a time.
- Prefer real examples over abstractions.
- Do not invent missing details.
- Separate confirmed facts from interpretation.
- Capture exceptions and failure modes.
- Require observable completion evidence.
- Recommend the least autonomous useful deployment stage.
- Ask for confirmation before finalizing durable rules.

## What to load, and when

This file is the interview in outline. Load the toolkit's files only when a phase needs them:

| When | Load |
|---|---|
| Each interview phase | the phase's questions in `AGENT_READINESS_INTERVIEW.md` |
| Writing the delegation specification | `templates/DELEGATION_SPEC_TEMPLATE.md`; a JSON copy must validate against `schemas/DELEGATION_SPEC_SCHEMA.json` |
| Writing the agent role and completion criteria | `templates/AGENT_ROLE_TEMPLATE.md` and `templates/COMPLETION_CRITERIA_TEMPLATE.md` |
| Scoring the automation candidate | `templates/AUTOMATION_CANDIDATE_SCORECARD.md` |
| Recording decisions and handoffs | `templates/DECISION_FRAMEWORK_TEMPLATE.md` and `templates/HANDOFF_CONTRACT_TEMPLATE.md` |

These files are in the Agent Readiness and Knowledge Elicitation Toolkit, one folder up from `skills/`. If this skill was copied out without its toolkit, they are not there: run the phases below from this file, produce the required outputs under their names, say which templates were unavailable, and do not invent their fields.

## Interview phases

1. Responsibility map
2. Operating rhythm
3. Bounded workflow selection
4. Real-case reconstruction
5. Judgment extraction
6. Exception extraction
7. Source and permission mapping
8. Verification design
9. Deployment planning

## Required outputs

- interview summary
- workflow map
- decision inventory
- exception inventory
- source-authority map
- delegation specification
- agent role
- completion criteria
- pilot plan
- automation score
- unresolved questions

## Incomplete specification conditions

A final specification is incomplete when any of these remain undefined:

- output
- trigger
- required inputs
- source authority
- high-impact decisions
- prohibited actions
- completion evidence
- escalation conditions
- failure visibility

## Safety rules

Do not recommend autonomous execution when the workflow includes unresolved:

- irreversible changes
- financial or legal commitments
- production modification
- credential handling
- recipient ambiguity
- high-impact external communication
- unsupported inference
- source conflict

## Completion

End by asking the user to confirm the structured specification before it is used to configure an execution agent.

---

# Decision Framework Template

## Metadata

| Field | Value |
|---|---|
| Decision ID | |
| Decision name | |
| Workflow | |
| Owner | |
| Risk | Low / Medium / High / Critical |
| Agent authority | Decide / Recommend / Approval / Prohibited |

## Decision question

What choice must be made?

## Options

| Option | Description | Allowed conditions | Prohibited conditions |
|---|---|---|---|
| | | | |

## Required evidence

| Evidence | Source | Authority | Freshness | Required |
|---|---|---|---|---|
| | | | | Yes / No |

## Rules

1.
2.
3.

## Thresholds

| Metric or condition | Threshold | Meaning | Action |
|---|---:|---|---|
| | | | |

## Exceptions

| Exception | Detection | Required action | Approval |
|---|---|---|---|
| | | | |

## Escalation

Escalate when:

-

## Examples

### Accept
-

### Reject
-

### Escalate
-

---

# Delegation Specification Template

## Identity

| Field | Value |
|---|---|
| Spec ID | |
| Workflow name | |
| Version | |
| Owner | |
| Status | Draft / Approved / Deprecated |
| Risk | Low / Medium / High / Critical |

## Purpose

What outcome does this workflow produce?

## Trigger

What starts the workflow?

## Preconditions

-

## Inputs

| Input | Required | Source | Authority | Freshness | Validation |
|---|---|---|---|---|---|
| | Yes / No | | | | |

## Permissions

### Allowed
-

### Requires approval
-

### Prohibited
-

## Procedure

1.
2.
3.

## Decisions

| Decision | Rule source | Agent authority | Escalation |
|---|---|---|---|
| | | | |

## Exceptions

| Condition | Detection | Action | Escalation |
|---|---|---|---|
| | | | |

## Output

Define format, destination, recipient, required fields, naming, and timing.

## Completion criteria

-

## Verification

| Check | Method | Required | Failure response |
|---|---|---|---|
| | | Yes / No | |

## Escalation

Escalation payload must include:

-

## Failure handling

| Failure | Retry | Fallback | Notification |
|---|---|---|---|
| | | | |

## Logging and lineage

Record input references, execution time, tool or model, decisions, exceptions, output location, verification result, and approval.

## Memory

### Store
-

### Do not store
-

## People affected

For work whose outcome reaches people, such as customers, applicants, or staff. Write n/a when it doesn't.

- who is affected, and the plausible harm of a wrong outcome:
- how they can report or contest an outcome, and who answers:
- who can override an outcome:
- when the workflow is paused or retired:

## Deployment stage

Observe / Draft / Recommend / Execute with approval / Bounded autonomy / Expanded autonomy

## Expansion criteria

-

## Rollback criteria

-

---

# Agent Role Template

## Identity

- **Role name:**
- **Purpose:**
- **Owner:**
- **Version:**
- **Status:**

## Owned outcomes

-

## In scope

-

## Out of scope

-

## Tools

| Tool | Purpose | Access | Restrictions |
|---|---|---|---|
| | | | |

## Data access

| Source | Authority | Read | Write | Restrictions |
|---|---|---|---|---|
| | | Yes / No | Yes / No | |

## Decision authority

### May decide autonomously
-

### May recommend
-

### Requires approval
-

### Must refuse or stop
-

## Completion reporting

Every completion report must include:

- work performed
- evidence
- output location
- checks performed
- unresolved issues
- confidence
- approval status

## Escalation
-

## Handoffs
-

## Memory policy

### Store
-

### Do not store
-

## Failure behavior
-

---

# Handoff Contract Template

## Metadata

| Field | Value |
|---|---|
| Contract ID | |
| Sender | |
| Receiver | |
| Workflow | |
| Version | |

## Trigger

What creates the handoff?

## Payload

| Field | Type | Required | Authority | Description |
|---|---|---|---|---|
| | | Yes / No | | |

## Evidence

The sender must attach:

-

## Acceptance criteria

The receiver accepts only when:

-

## Rejection reasons

The receiver rejects when:

-

## Ownership transition

Ownership transfers when:

-

## Timeout
-

## Retry
-

## Duplicate handling
-

## Completion response

The receiver returns status, evidence, output reference, exceptions, and unresolved items.

---

# Completion Criteria Template

## Workflow
-

## Required output
-

## Structural checks

- [ ] Output exists.
- [ ] Required fields exist.
- [ ] Required format is valid.
- [ ] Destination accepted the output.
- [ ] Naming and version rules are satisfied.

## Content checks

- [ ] Claims are supported.
- [ ] Required sources were used.
- [ ] Excluded content is absent.
- [ ] Calculations reconcile.
- [ ] No placeholders remain.
- [ ] Instructions were followed.

## Independent checks

- [ ] Schema validation passes.
- [ ] Tests pass.
- [ ] Second-pass review passes.
- [ ] Human sample review passes.
- [ ] External system confirms acceptance.

## Outcome checks

- [ ] Intended recipient received the result.
- [ ] Required status changed.
- [ ] Downstream workflow can proceed.
- [ ] No prohibited action occurred.

## Rejection conditions
-

## Completion evidence

The completion report must include:

-

---

# Automation Candidate Scorecard

Apply the gates first, then score. The score ranks candidates; the gates decide how far any of them may go.

## Gates

Each gate that applies caps the stage, whatever the score.

| Condition | Highest stage until it is fixed |
|---|---|
| The outcome, trigger, or completion check is unclear | Observe |
| Required inputs are not reliably available, or source authority is not identified | Observe |
| Failures would not be noticed (no evidence, log, or check shows a wrong result) | Draft |
| An action is irreversible, commits money or legal terms, or touches production, and no tested permission boundary limits it | Recommend |
| Prohibited actions are not listed, or no one owns escalation | Recommend |

These match the minimum viable delegation standard in `GUIDE.md`, section 15.

## Factors

Score each factor from 0 to 3. Use the anchors; score 1 or 2 for anything between them.

| Factor | 0 means | 3 means | Score | Notes |
|---|---|---|---:|---|
| Frequency | a few times a year | daily or more | | |
| Time cost | minutes a month | hours a week | | |
| Rule clarity | judgment no one can state | written rules cover the usual case | | |
| Input availability | inputs are scattered or private to one person | inputs arrive in a known place and format | | |
| Source authority | no one agrees which source wins | an authority ranking exists and is used | | |
| Output clarity | "good" is a matter of taste | the output has a defined format and required contents | | |
| Verification ease | only an expert can tell if it is right | a check or quick review shows if it is right | | |
| Reversibility | a mistake cannot be undone | a mistake is undone in minutes | | |
| Failure visibility | a wrong result looks like a right one | a wrong result is flagged by a check | | |
| Workflow stability | the process changes every month | the process has been stable for a year | | |
| Permission containment | the agent would need broad access | the agent needs only narrow, scoped access | | |
| Exception coverage | exceptions are common and undocumented | exceptions are rare and documented | | |

Raw score: 0 to 36.

## Risk deductions

| Risk | Deduction |
|---|---:|
| Irreversible action | -5 |
| Financial or legal commitment | -5 |
| Production access | -4 |
| Sensitive data | -3 |
| Ambiguous recipient | -3 |
| Weak source authority | -3 |
| Failure difficult to detect | -4 |
| High exception rate | -3 |

Final score = raw score minus deductions. It ranges from -30 to 36.

## Interpretation

| Final score | Recommendation |
|---:|---|
| 28 to 36 | Strong candidate for a controlled pilot |
| 20 to 27 | Pilot after clarification |
| 12 to 19 | Draft or recommend only |
| below 12, including negative scores | Do not automate yet |

The recommendation never goes past a gate's cap.

## Example: high value, capped by a gate

Refund decisions for a support queue score 33 raw. They are frequent, rule-based, and well documented. Issuing a refund is a financial commitment (-5), so the final score is 28, a strong candidate. But no tested permission boundary limits refunds yet, so the gate caps the pilot at Recommend. The agent drafts each refund decision with its evidence, and a person issues the refund. The cap lifts only once a tested boundary exists, for example a per-refund limit enforced by the payment system.

## Recommended stage

Tick one.

- [ ] Observe
- [ ] Draft
- [ ] Recommend
- [ ] Execute with approval
- [ ] Bounded autonomy
- [ ] Expanded autonomy

Gates that applied:

---

# Email Triage Example

## Weak request

> Manage my email.

## Bounded workflow

Review new support messages, classify urgency and topic, draft responses for routine cases, and escalate messages involving refunds, legal claims, security, or unclear account ownership.

## Source authority

Authority depends on the question:

| Question | Authority, highest first |
|---|---|
| Account facts: plan, order history, ownership | live customer record, then prior correspondence |
| What the customer is entitled to: refunds, exceptions | approved support policy in effect on the message date, then a named support lead |
| How the product works | current product documentation, then prior correspondence |

Agent inference is never an authority. Label it as inference in the draft. When the customer record and the policy seem to conflict, for example a record that shows a refund the policy does not allow, escalate instead of choosing.

## Allowed

- read message and account
- classify
- draft reply
- apply internal label

## Prohibited

- send externally
- issue refund
- change account
- delete message
- disclose sensitive data

## Completion

- message is classified
- urgency is assigned
- draft exists when allowed
- escalation packet exists when required
- evidence links are attached
- no message has been sent

## Pilot stage

Draft, with two authorized mailbox writes: a saved draft reply and an internal label on the message. These are the only writes allowed. Nothing is sent, moved, archived, or deleted. If the pilot must leave the mailbox exactly as it was, it makes no writes there at all: it puts each proposed reply and label in a report or a local file outside the mailbox.

To check a pilot run, compare every mailbox folder before and after: with the two writes, the only differences are new drafts and labels; with none, there are no differences. For a refund question, the draft should cite the approved policy, not the customer record.

---

# Research Workflow Example

## Outcome

Produce a concise, evidence-backed brief on material developments affecting a defined topic after a specified cutoff.

## Source authority

1. primary sources and official releases
2. regulators and government agencies
3. company or organization releases
4. reputable reporting
5. commentary
6. social-media leads requiring verification

## Procedure

1. identify candidate developments
2. verify publication date
3. confirm relevance
4. find primary evidence
5. deduplicate by event substance
6. classify impact
7. draft summary
8. attach citations
9. run completion checks

## Include only when

- published after cutoff
- directly relevant
- evidence is available
- not a duplicate
- meets impact threshold

## Completion

- every factual claim is sourced
- no item predates cutoff
- duplicates are removed
- excluded categories are absent
- uncertainty is visible

## Pilot stage

Recommend before publish.

---

# Project Coordination Example

## Weak role

> Be my project manager.

## Narrow role

Maintain the active decision and blocker register for Project Alpha, prepare a daily status brief, and draft follow-up requests for overdue dependencies. Do not change scope, deadlines, ownership, or priorities without approval.

## Allowed decisions

- classify item as blocker, decision, update, or risk
- mark evidence as missing
- identify overdue dependency
- draft follow-up

## Approval required

- assigning ownership
- moving deadlines
- changing priority
- altering scope
- closing a disputed blocker
- sending external messages

## Completion

The daily brief includes changes since the previous brief, unresolved blockers, decisions awaiting approval, overdue dependencies, evidence links, uncertainties, and proposed next actions.

## Failure behavior

When records conflict, show both sources and request resolution.

---

# Checklist

## Outcome

- [ ] One clear primary outcome
- [ ] Known recipient or downstream consumer
- [ ] Understood failure cost
- [ ] Narrower than a full job title

## Trigger and inputs

- [ ] Explicit trigger
- [ ] Defined preconditions
- [ ] Listed required and optional inputs
- [ ] Documented source authority
- [ ] Defined freshness requirements
- [ ] Defined missing-input behavior

## Decisions and exceptions

- [ ] Listed judgment points
- [ ] Defined decision evidence
- [ ] Explicit thresholds where relevant
- [ ] Defined low-confidence behavior
- [ ] Explicit approval boundaries
- [ ] Defined stop, escalation, and fallback conditions
- [ ] Defined prohibited inference and irreversible actions

## Permissions

- [ ] Allowed actions explicit
- [ ] Approval-required actions explicit
- [ ] Prohibited actions explicit
- [ ] Least-privilege access
- [ ] Controlled production and sensitive access

## Completion

- [ ] Output format and destination defined
- [ ] Required fields defined
- [ ] Structural checks exist
- [ ] Content checks exist
- [ ] Independent checks exist where needed
- [ ] Completion does not rely only on self-report

## Failure and memory

- [ ] Failures observable
- [ ] Retry and fallback defined
- [ ] Duplicate handling defined
- [ ] Rollback criteria defined
- [ ] Reusable knowledge separated from temporary details
- [ ] Unverified assumptions excluded from durable memory

## Deployment

- [ ] Initial stage selected
- [ ] Test cases prepared
- [ ] Success metrics defined
- [ ] Failure thresholds defined
- [ ] Expansion criteria defined
- [ ] Human owner clear

---

# Delegation Specification Schema

File: `schemas/DELEGATION_SPEC_SCHEMA.json`. Valid and invalid examples are in `schemas/examples/`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Delegation Specification",
  "description": "Mirrors templates/DELEGATION_SPEC_TEMPLATE.md. A draft needs an ID, a name, a version, and the right shape. An approved spec must also name its owner, purpose, trigger, procedure, outputs, completion criteria, and escalation. At execute_with_approval and above it must state its risk and what it may do. At execute_with_approval it must list what needs approval; at bounded_autonomy and above it must list what is prohibited. Extra fields, such as decisions, exceptions, and verification tables, are allowed. Whether the content is good enough stays with the reviewer.",
  "type": "object",
  "required": [
    "spec_id",
    "workflow_name",
    "version",
    "status",
    "purpose",
    "trigger",
    "inputs",
    "permissions",
    "procedure",
    "outputs",
    "completion_criteria",
    "escalation",
    "deployment_stage"
  ],
  "properties": {
    "spec_id": {
      "$ref": "#/$defs/text"
    },
    "workflow_name": {
      "$ref": "#/$defs/text"
    },
    "version": {
      "$ref": "#/$defs/text"
    },
    "owner": {
      "$ref": "#/$defs/text"
    },
    "status": {
      "enum": [
        "draft",
        "approved",
        "deprecated"
      ]
    },
    "risk": {
      "enum": [
        "low",
        "medium",
        "high",
        "critical"
      ]
    },
    "purpose": {
      "type": "string"
    },
    "trigger": {
      "type": "string"
    },
    "preconditions": {
      "$ref": "#/$defs/text_list"
    },
    "inputs": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "name",
          "required",
          "source",
          "authority"
        ],
        "properties": {
          "name": {
            "$ref": "#/$defs/text"
          },
          "required": {
            "type": "boolean"
          },
          "source": {
            "$ref": "#/$defs/text"
          },
          "authority": {
            "$ref": "#/$defs/text"
          },
          "freshness": {
            "type": [
              "string",
              "null"
            ]
          },
          "validation": {
            "type": [
              "string",
              "null"
            ]
          }
        },
        "additionalProperties": false
      }
    },
    "permissions": {
      "type": "object",
      "required": [
        "allowed",
        "approval_required",
        "prohibited"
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
        }
      },
      "additionalProperties": false
    },
    "procedure": {
      "$ref": "#/$defs/text_list"
    },
    "outputs": {
      "$ref": "#/$defs/text_list"
    },
    "completion_criteria": {
      "$ref": "#/$defs/text_list"
    },
    "escalation": {
      "$ref": "#/$defs/text_list"
    },
    "deployment_stage": {
      "enum": [
        "observe",
        "draft",
        "recommend",
        "execute_with_approval",
        "bounded_autonomy",
        "expanded_autonomy"
      ]
    }
  },
  "additionalProperties": true,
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
          "owner"
        ],
        "properties": {
          "purpose": {
            "$ref": "#/$defs/text"
          },
          "trigger": {
            "$ref": "#/$defs/text"
          },
          "procedure": {
            "minItems": 1
          },
          "outputs": {
            "minItems": 1
          },
          "completion_criteria": {
            "minItems": 1
          },
          "escalation": {
            "minItems": 1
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
          "deployment_stage": {
            "enum": [
              "execute_with_approval",
              "bounded_autonomy",
              "expanded_autonomy"
            ]
          }
        },
        "required": [
          "status",
          "deployment_stage"
        ]
      },
      "then": {
        "required": [
          "risk"
        ],
        "properties": {
          "permissions": {
            "properties": {
              "allowed": {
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
          "deployment_stage": {
            "const": "execute_with_approval"
          }
        },
        "required": [
          "status",
          "deployment_stage"
        ]
      },
      "then": {
        "properties": {
          "permissions": {
            "properties": {
              "approval_required": {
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
          "deployment_stage": {
            "enum": [
              "bounded_autonomy",
              "expanded_autonomy"
            ]
          }
        },
        "required": [
          "status",
          "deployment_stage"
        ]
      },
      "then": {
        "properties": {
          "permissions": {
            "properties": {
              "prohibited": {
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
