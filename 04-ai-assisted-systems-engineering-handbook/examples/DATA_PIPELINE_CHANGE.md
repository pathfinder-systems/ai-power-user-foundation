# Example: Data Pipeline Change

## Objective
Add a derived metric without changing source fields or historical artifacts.

## Must
Preserve source data, missingness, lineage, and downstream compatibility.

## Must not
Convert missing values to zero, silently drop invalid rows, or rewrite history.

## Validate
Schema, fixtures, invalid input, lineage, and consumer compatibility.
