# Instruction Files

Instruction files are the files an agent tool loads on its own at the start of a session: `AGENTS.md`, and tool-specific files such as `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, and rule folders.

They are layer 1 and layer 3 of the workspace model (global rules and project-local context). They load every session, so every line costs context and attention in every task.

## 1. One source, many pointers

`AGENTS.md` is an open format for guiding coding agents, now stewarded by the Agentic AI Foundation under the Linux Foundation. Many agent tools read it.

- Keep one canonical file, usually `AGENTS.md`.
- Make each tool-specific file point to it instead of copying it. There are three ways:
  - a symbolic link, which the AGENTS.md site suggests when migrating an existing file;
  - the tool's import syntax, for example a `CLAUDE.md` that contains the line `@AGENTS.md`;
  - tool settings that name `AGENTS.md` as the context file, which Gemini CLI and Aider document.
- Put only tool-specific additions in the tool's own file, below the pointer.

Copies drift. When two files disagree, the agent follows whichever one it loaded, and you can't tell which.

## 2. Nested files

A large repository can have an `AGENTS.md` in each package. Use nested files for package-specific commands and rules. State each global rule once, at the root.

How the files combine depends on the tool. As checked in December 2026:

- The AGENTS.md format says the file nearest the edited code wins, and explicit chat instructions override everything.
- Some tools load every file from the repository root down to the working folder and join them, closer files last. A root rule still reaches nested packages unless a closer file contradicts it.
- Some tools load a subfolder's file only when the agent starts working in that folder, so its rules are absent until then.
- Some tools read `AGENTS.md` only when their own file is missing, or only when a setting says to.

Check your tool's documentation, and test the behavior you rely on (section 7). Don't write a nested file whose purpose is to override a root rule; state the exception in the root rule instead.

Instruction files are context, not enforcement. A chat message or a closer file can change what the agent tries to do. It cannot change what permission settings and hooks allow. Put rules that must always hold there (Toolkit 04's `HOOKS_AS_ENFORCEMENT.md`).

## 3. What belongs

- a one- or two-sentence project overview;
- exact build, test, lint, and run commands;
- a layout and routing table that points to owner documents;
- rules that prevent realistic failures, each with a short reason;
- protected paths and systems;
- the definition of done and the return format;
- where current status lives.

## 4. What does not belong

- secrets or secret values;
- current status, which goes stale: link to the status map instead;
- long procedures: link to them;
- history and changelogs;
- rules for situations that never happen;
- content copied from linked documents;
- one person's preferences in a shared file: put them in that person's user-level file.

## 5. Size

There is no universal limit. A practical default is under 200 lines for a root file. When a file grows past its budget, move detail into linked documents the agent opens when a task needs them. The Agent Skills format uses the same idea: a short description loads every session, and the full instructions load only when needed.

## 6. Lint checks

Run deterministic checks on every change to an instruction file, and in CI:

| Check | Why |
|---|---|
| Referenced paths and imports exist | A broken route sends the agent searching or guessing. |
| Size is within budget | Long files dilute the rules that matter. |
| No secrets | Instruction files are read by every session and often committed. |
| No machine-specific absolute paths | They break for everyone else and reveal local details. |
| No lines copied between instruction files | Copies drift apart. |
| Tool-specific files point to `AGENTS.md` | Otherwise they are a second source of truth. |
| No leftover placeholders such as TODO or TBD | Unfinished rules look like real ones. |
| Time-bound wording is flagged for review | "Currently" and dated statements go stale. |

`tools/instruction_lint.py` runs these checks with the Python standard library:

```text
python tools/instruction_lint.py path/to/repository
python tools/instruction_lint.py path/to/repository --max-lines 150 --json
python tools/instruction_lint.py path/to/repository --strict --require
```

It exits 0 when nothing fails, 1 when a check fails, and 2 on a usage error. `--strict` also fails on warnings. Finding no instruction files is a pass by default, which suits a workspace that has none yet; add `--require` where they should exist, so a missing or renamed file fails. No output shows a value that looks like a secret: on such a line, the other findings give only the check and the line number.

Some checks need judgment and belong in the workspace audit instead: contradictions between files, rules without reasons, and rules that no longer match the code.

## 7. Do the rules work?

Lint shows that a file is well-formed, not that agents follow it. To test that, give an agent a task where the rule matters and grade what it did; Toolkit 03's `AGENT_BEHAVIOR_TESTS.md` shows how. When a rule is broken repeatedly, enforce it with a permission rule or hook; see Toolkit 04's `HOOKS_AS_ENFORCEMENT.md`.

## 8. When to review

- build, test, or run commands change;
- files or folders move;
- a new protected area appears;
- an agent repeats a mistake;
- the team adopts a new agent tool;
- a scheduled review of recent review comments proposes new rules; a person approves each one (Toolkit 04's `VERIFICATION_FIRST_ENGINEERING.md`, section 9).

Instruction files steer an agent that acts with your permissions. Review changes to them as security-sensitive changes.
