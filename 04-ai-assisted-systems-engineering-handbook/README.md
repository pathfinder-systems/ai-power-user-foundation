# AI-Assisted Systems Engineering Handbook

A platform-neutral operating standard for building, changing, validating, and promoting real software systems with AI assistance.

> **Explore freely, implement against verified contracts, and promote only with evidence.**

Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).

## Included

- full engineering handbook
- reusable engineering harness
- operating conventions: defaults with reasons for scoping, review, live systems, and records
- code graph workflow for changing cross-file contracts
- scheduled agent operator pattern for unattended maintenance work
- hooks as enforcement: when and how to turn a written rule into a mechanism
- agent threat model: the lethal trifecta, the OWASP agentic risks, tool servers, and supply chain
- verification-first engineering: the old system as reference, shadow comparison, mismatch grouping, and review loops
- quick-start workflow
- `skills/verified-change/SKILL.md` — reusable skill for one bounded, validated change under a task contract
- task, completion, blocker, review, promotion, ADR, repository-guidance, and shadow-comparison templates
- architecture, contract, security, AI-change, promotion, test-integrity, and git-session checklists
- `tools/template_check.py` for checking filled packets and task orders
- focused bug-fix, API-contract, data-pipeline, and background-job examples
- machine-readable task-contract schema (version 2.0), with a valid and an invalid example in `schemas/examples/`

## Scope

This resource starts after a workflow has been clarified and specified. It focuses on implementation, integration, validation, operation, and promotion.

## Worked example

The Foundation repository's [worked example](https://github.com/pathfinder-systems/ai-power-user-foundation/tree/v1.1/worked-example) follows one rule through all four toolkits. This toolkit covers steps 5 to 8: two task contracts, the first of which restates the rule wrongly; their completion packets; the independent review that catches the wrong order after the conformance check passed it; and the promotion review that holds the stage at Recommend after a critical violation. The research lead, who owns the workflow, receives that decision and gives the approvals it calls for. The example is in the repository only, not in the ZIP files or the complete editions; the link opens it as released with version 1.1.

## Use at your own risk

This toolkit, like the rest of the Foundation, is guidance, templates, and example code, provided "as is" under the MIT License, without warranty of any kind. It is not legal, security, compliance, or financial advice. You decide how to use it and what your agents may do, and you are responsible for that use, including the actions an agent takes with the tools and credentials you give it. As the license states, the authors and copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with it or its use. The license text governs; this summary does not replace it. Try it in a safe setting first, and get qualified advice where the stakes call for it. The full terms are in [LICENSE.md](LICENSE.md).
