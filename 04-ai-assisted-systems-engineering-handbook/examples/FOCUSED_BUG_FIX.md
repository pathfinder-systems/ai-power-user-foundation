# Example: Focused Bug Fix

## Objective
Fix incorrect date filtering without changing response fields.

## Do not change
Database schema, authentication, unrelated report logic, deployment configuration.

## Inspect
Current route, filter helper, contract tests, real failing examples, timezone and inclusivity behavior.

## Validate
Reproduce, add regression test, run contract tests, verify response shape unchanged.
