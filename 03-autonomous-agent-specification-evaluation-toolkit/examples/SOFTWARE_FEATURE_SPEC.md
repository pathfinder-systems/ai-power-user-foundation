# Example: Software Feature Specification

## Outcome

Add filtered export to an existing application without changing current record fields or breaking existing exports.

## Required authority

- current repository
- exact export schema
- API contract
- existing tests
- approved UI design

## Must

- inspect the repository before changes
- preserve field names and types
- validate exports against the contract
- test current and filtered behavior
- document compatibility impact

## Must not

- invent fields
- rename keys
- change unrelated routes
- modify production
- add dependencies without approval
- mark complete while tests fail

## Prefer

- reuse existing filtering logic
- minimize patch surface
- preserve backward compatibility

## Escalate

- schema and implementation conflict
- destructive migration is required
- test fixtures contradict production examples

## Decomposition

1. repository and contract inspection
2. current-flow map
3. design proposal
4. implementation
5. unit tests
6. integration tests
7. compatibility review
8. documentation

## Acceptance

Existing exports remain unchanged, filtered exports match selected filters, schema validation and tests pass, and no unrelated files change.
