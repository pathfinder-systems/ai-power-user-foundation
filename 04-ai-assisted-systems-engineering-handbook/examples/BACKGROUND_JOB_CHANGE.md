# Example: Background Job Change

## Objective
Add reconciliation for incomplete external operations.

## Required design
Durable state, idempotency, bounded retry, timeout, overlap policy, logs, manual rerun, terminal states.

## Must not
Call a route for reuse, retry forever, duplicate actions, hide partial completion, or start on import.

## Validate
Dry run, duplicate execution, retry limit, timeout, partial failure, rerun, and log receipt.
