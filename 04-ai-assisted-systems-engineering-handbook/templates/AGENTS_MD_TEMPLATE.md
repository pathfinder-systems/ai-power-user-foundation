# Engineering Guardrails

## Evidence first

Before changing a route, function, field, schema, database column, environment key, artifact path, or cross-file contract:

1. inspect the current source of truth
2. identify consumers and tests
3. do not invent, rename, coerce, or drop fields without authority
4. preserve compatibility unless explicitly approved

## Scoped changes

Keep each task focused. Do not mix unrelated cleanup or refactors into requested work.

## Architecture

- keep entrypoints thin
- keep business rules testable
- bound external systems behind adapters
- make jobs and routes call shared application logic
- avoid hidden global state and import-time side effects

## Failure handling

- no bare exceptions
- no silent defaults
- preserve missing, stale, invalid, and unavailable states
- include useful error context

## Security

- do not expose secrets
- use least privilege
- prefer structured tools over arbitrary shell
- require approval for production, destructive, or external side effects

## Validation and completion

Report what ran, what passed, what failed, what did not run, files changed, behavior changed, protected non-changes, risks, rollback, and next action.
