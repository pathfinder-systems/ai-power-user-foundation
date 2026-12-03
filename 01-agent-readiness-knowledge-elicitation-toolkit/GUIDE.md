# From Human Expertise to Reliable Agent Delegation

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
