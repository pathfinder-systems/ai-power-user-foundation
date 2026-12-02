# Example: API Contract Change

## Objective
Add an optional filter while preserving existing behavior when absent.

## Inspect
Request schema, route, downstream consumers, clients, fixtures, contract tests.

## Must
Validate the new field, document type and nullability, preserve response fields, add compatibility tests.

## Must not
Rename fields, infer undocumented defaults, or change unrelated routes.
