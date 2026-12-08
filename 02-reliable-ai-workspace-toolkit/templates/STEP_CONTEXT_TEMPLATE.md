# Step Context Template

The contract for one step of a staged pipeline. Put a filled copy in the step's folder as CONTEXT.md. It tells the agent working this step what to read, what to do, what to write, and how to tell the output is done, so the agent loads this step's context and nothing else. See the staged pipeline in `examples/SAMPLE_FOLDER_STRUCTURE.md`.

## Step

- Number and name:
- Comes after:
- Feeds:
- Reviewer of this step's output:

## Read

| File or folder | Why | What matters in it |
|---|---|---|
| | | |

Anything not listed here is not part of this step. Do not load it. Point to rules where they live; do not copy them here.

## Do

The instructions for this step only, in plain steps. Name each rule that applies and where it lives.

## Write

| Output | Where | Format |
|---|---|---|
| | output/ | |

Write nothing outside this step's output folder.

## Check

How to tell the output is done, before the next step reads it:

- the deterministic check, if one exists, such as a schema, a linter, or a script, with its command
- the acceptance criteria this step must meet
- what the reviewer looks at, and what they sign off

## Stop

When to stop and ask instead of continuing, such as an input that is missing, two sources that disagree, or a check that fails twice.
