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
