# Hooks as Enforcement

An instruction asks. A permission rule, hook, or check enforces.

Agents follow instruction files most of the time. For a rule whose violation is costly or hard to undo, most of the time is not enough. Move that rule out of prose and into a mechanism the agent's actions must pass through.

## 1. The enforcement ladder

From weakest to strongest:

| Level | Example | Holds when |
|---|---|---|
| Note in chat or memory | "don't edit generated files" | the agent recalls it |
| Instruction-file rule | a line in `AGENTS.md` | the file is loaded and the rule is followed |
| Checklist or packet field | "Protected non-changes" in a completion packet | someone reads the packet |
| Test, linter, or drift check | a test fails when a generated file differs from its generator's output | the check runs |
| Permission rule or hook | writes to `generated/` are blocked before they happen | the action passes through the agent harness |
| Architecture | generated files are built at deploy time and never committed | always: the mistake cannot be made |

Move a rule up one level when:

- it was broken more than once;
- a violation is expensive, public, or hard to undo;
- it can be checked mechanically.

Leave a rule in prose when following it takes judgment. A hook that tries to judge becomes a source of false blocks that people learn to switch off.

Many good rules start as review comments. Have an agent group recurring comments into proposed rules on a schedule, and have a person approve them; see the memory loop in `VERIFICATION_FIRST_ENGINEERING.md`.

## 2. Hook points

Most agent tools offer similar points in a session's life, under different names:

| Point | Typical use |
|---|---|
| Session start | load the handoff card; show the branch, uncommitted files, and workstream status |
| Prompt submitted | add the current date or status; flag requests that touch protected areas |
| Before a tool call | block writes to protected paths; block dangerous commands; require a task order ID before commands against live systems |
| After a tool call | format, lint, or run fast tests on changed files; record the action in a ledger |
| Before context compaction | write working notes to the handoff file |
| Stop or end of turn | refuse to finish while required checks fail or the completion packet is missing |
| Subagent start and stop | apply the same rules to delegated work; collect the subagent's packet |

## 3. Permission rules first, hooks for logic

A fixed allow or deny, such as "never force-push" or "never read `.env` files", belongs in the tool's permission settings where they exist. At least one tool's documentation recommends its permission system over hooks for a hard allow or deny, because hook matching is best-effort.

Use a hook when the decision needs logic: a path list kept in a registry, the current branch, whether an approved task order exists, or what a shell command actually does.

## 4. Design rules

1. **Fast and deterministic.** A hook runs on every matching action. Slow or flaky hooks get disabled.
2. **Say what to do instead.** The block message is an instruction to the agent: name the rule, the reason, and the next step, for example "write a blocker packet and ask the owner".
3. **Choose fail-open or fail-closed on purpose.** In many tools a hook that times out or crashes lets the action continue. A safety hook should fail closed where the tool allows it. A convenience hook, such as a formatter, can fail open.
4. **Cover every path to the same effect.** A write blocked in the edit tool may still happen through the shell (`sed -i`, `>` redirection), a script, a subagent, or a tool server. List the paths and test each one. Check your tool's documentation for whether hooks run inside subagents.
5. **Keep hooks in the repository, under review.** Hook and permission files are security-sensitive. A change that weakens them gets the same review as a change to authentication.
6. **Test hooks with fixtures.** Keep sample inputs for allowed and blocked cases, and run them in CI. Then break the hook on purpose, for example by removing one condition, and confirm that a fixture fails; see section 10 of `VERIFICATION_FIRST_ENGINEERING.md`.
7. **Log decisions.** Record each block with time, rule, and a redacted summary of the input, so you can see what the agent tried.
8. **No secrets** in hook code, hook configuration, or hook output.
9. **Hooks run with your permissions.** A hook from a plugin or shared configuration is code running on your machine. Review it like any dependency.
10. **Block and explain; don't rewrite silently.** A hook that quietly changes the agent's command makes the transcript describe something that did not happen.

A hook stops the agent from taking an action through its harness. It is not a sandbox: other processes, and anything the agent starts outside the harness, are not covered. Real isolation needs operating-system permissions, containers, or separate credentials.

## 5. Example: block writes to protected paths

The input format below is Claude Code's `PreToolUse` event, checked in December 2026. Other tools use different event names and payloads, so adapt the parsing and keep the logic.

```python
#!/usr/bin/env python3
"""Block edits to protected paths (Claude Code PreToolUse hook).

Reads the pending tool call as JSON on stdin. Exit code 2 blocks the
call and sends stderr to the agent. Exit code 0 leaves the decision to
the normal permission flow.
"""
import fnmatch
import json
import os
import posixpath
import sys

PROTECTED = ["config/production/*", "migrations/applied/*", ".env", ".env.*", "*.pem"]
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def block(message: str) -> int:
    print(message, file=sys.stderr)
    return 2


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return block("Hook could not read the tool call, so it was blocked. Ask the owner.")
    if not isinstance(event, dict):
        return block("Hook received an event it does not recognize, so it was blocked. Ask the owner.")
    if event.get("tool_name") not in WRITE_TOOLS:
        return 0
    tool_input = event.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not raw:
        return block("Hook found no file path in a write call, so it was blocked. Ask the owner.")
    # Patterns are relative to the project root, not to the session's current
    # folder, which can be a subfolder.
    root = os.environ.get("CLAUDE_PROJECT_DIR") or str(event.get("cwd") or "")
    root = posixpath.normpath(root.replace("\\", "/")) if root else ""
    path = posixpath.normpath(str(raw).replace("\\", "/"))
    if root and path.lower().startswith(root.lower() + "/"):
        path = path[len(root) + 1:]
    name = path.rsplit("/", 1)[-1]
    for pattern in PROTECTED:
        if fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(name, pattern):
            return block(
                f"Blocked: {path} matches protected pattern '{pattern}'. "
                "Do not edit it. Record it in a blocker packet and ask the owner."
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Register it in the project's `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit|NotebookEdit",
        "hooks": [{ "type": "command", "command": "python3 .claude/hooks/protect_paths.py" }]
      }
    ]
  }
}
```

What the example assumes, so you can check it against your setup:

- **The trusted root** is the project folder, which Claude Code passes to hooks as `CLAUDE_PROJECT_DIR`; the event's `cwd` is only a fallback. Using the session's current folder instead would let a session that moved into a subfolder write to `config/production/` unblocked. If sessions work in separate worktrees, each worktree is its own root; check how your tool reports it.
- **Paths are normalized** first, so `src/../config/production/x` is caught.
- **Writes outside the project root** are left to the normal permission flow, except for file names such as `.env` and `*.pem`, which are blocked anywhere.
- **Unrecognized input fails closed:** an event it cannot parse, or a write call with no path, is blocked (rule 3).

Before turning blocking on, run harmless fixtures through it (rule 6): an allowed edit, a protected edit from the project root, the same edit from a subfolder, a `..` path, and malformed input. Check each exit code. Repeat the fixtures for every tool you adapt it to.

This hook does not stop the shell from writing the same files. Pair it with a permission rule that denies those shell writes, or with a CI check that fails when a protected path changes. That is rule 4 in practice. The permission boundary is where the policy is actually enforced; verify it there too.

## 6. Stop checks

A stop hook can refuse to end a turn until conditions hold: tests pass, the completion packet or blocker packet exists, and `python tools/template_check.py <packet> --complete` passes on it.

Use `--complete` here. Without it the checker is in draft mode, where empty sections and unchanged choices are only warnings, so an untouched template would pass. Complete mode also fails:

- a section that is empty, holds only an HTML comment or lines that show no letter or digit, such as an empty link or a ticked box with no words after it, or still shows the template's guidance;
- a checklist with nothing ticked and no words beside it that say why, and a decision marked "Tick one." without exactly one box ticked;
- a field the template offers as choices separated by " / ", in a section's first line or in a table cell such as Status, Risk, or Yes / No, that does not take exactly one of them. An explanation may follow the choice if it names none of the others. A later paragraph of the section that shows another of the choices and nothing else, such as Blocked or `**Blocked**` under Complete, fails too. Bold text right above a list or a table is a label for it, not an answer, and so is a line that ends in a colon; a choice in `code` is an example, as in a code block;
- a section whose heading or label is not written exactly as the template writes it, in plain words, such as Human approval (example only), Human approval?, or `**Status**`: it names no section, so the section counts as missing;
- a table that takes a choice whose header row is not exactly the template's, in a section that holds a table, or that is not there at all above the first section, as in the task contract;
- a labeled row such as Status, or a named row of a fixed table such as the audit's health scorecard, that was deleted, appears more than once, or is labeled otherwise than the template labels it, such as Risk (actually Low), Risk?, or `**Risk**`, a word in another alphabet beside it included;
- TBD, TBC, TODO, FIXME, or XXX in capitals anywhere in the text, the title and the lines above the first section included, unless all of it is in one `code` span on one line, with other words on that line or in that table cell. Quotation marks do not exempt it: "TBD" fails. A section, a table cell, or a line that is a placeholder and nothing else fails in `code` and in small letters too, except todo alone in a cell or on a line, which may be a task's state. So does a section, a cell, a paragraph, or a list item that says only "to be determined" or "to be confirmed". No mark between or beside its letters hides it, in any mix: `T**B**D`, `T_B_D`, `p*TBD`, and `p*T**B**D` fail too, as does ``T`B`D``, where code holds only part of it, while `my_TODO` passes. A letter that only looks like a Latin one, such as a Cyrillic one, is read as itself, so a placeholder written with one is not found;
- anything that decides the packet and is not written so the checker reads it exactly as GitHub shows it: a choice that is not one line of plain words with nothing else in its paragraph; a section heading or label, a table header, or a row label that may be read as the template's and is not written as the template writes it, such as `**Risk**`, `St**at**us`, `Status###`, ``St`at`us (old)``, `**Status:**`, `Status (old [1) x]`, a heading that reads `Status: Blocked`, or a line that is only `Status` or starts `**Status** Blocked`, `Status - Blocked`, or `Status=Blocked`; a first line that is not a title written with one `#`, or that gives a section's name; a heading not written with `#`s at the start of its line, such as one made by a line of `-` under a line of text, or one inside a quote or a list item, and a section's label that does not start its line, or that comes right after a line of text, a list item, or a quote; a decision not ticked as `- [x] label`, or an item whose label is not exactly the template's, such as approved? or approved (actually rejected); a box anywhere not written `- [ ] label` or `- [x] label` at the start of its line with its label on that line, or one above the first section, or, in a section with boxes, a line indented outside code, or a rule, which GitHub may show inside an item or between items; on any line, in code as well, a no-break or other unusual space, or a control character; and, anywhere outside code, HTML or a `<` before anything but a space, a character reference such as `&#66;`, an emoji code such as `:x:`, a web address written bare with a backtick or a bracket in it, a comment beside other text, a link inside a link, a link whose path or title runs onto the next line or holds a bracket or a backtick, an image whose description holds a bracket, a backtick, a `<`, or a backslash, a fence that does not start its line, a table row that does not start and end with `|`, a line that starts with `|` but is in no table, a table whose second row is not a delimiter row with a cell for each header cell, or a row wider than its header. Each failure says how to write it plainly.

The templates write every section name with a capital. So a name in small letters is read as your own words, not as a section, in a sentence that is wrapped right before it, unless a colon comes right after it, as in `**status:** blocked`, and at the start of a setting: `status=200`, in code or not, or `status: 200` or `rollback --to 1.2`, all in one code span. A line that starts with a name in any other way fails; if it is not a section, start it with another word.

What the checker promises is to catch ordinary mistakes: a section left out or empty, a placeholder left in, a choice not made, a decision ticked twice or not at all, and a second section or row that gives another answer. A packet that passes with one of these, written the way someone would write it by hand, is a defect in the checker. It does not promise to read all Markdown as GitHub does, which a small script cannot.

These are known limits, not defects:

- Markdown arranged so that GitHub shows something other than what the checker reads, such as marks, escapes, code, and quotes combined in ways nobody would write by hand;
- a second answer under a name followed by other words with no colon, dash, or symbol between them, such as Status old or Status, old, which is read as another name;
- a second answer that is not written as one, such as a paragraph "Blocked pending credentials." under Complete, which is read as an explanation, or status=blocked in small letters, which is read as a setting;
- a letter that only looks like a Latin one, and text between `$` signs, which GitHub may show as math, both read as written;
- plain Markdown that the checker refuses though GitHub would show it as meant, since refusing unusual Markdown is by design.

So use the checker to catch slips, not someone who sets out to mislead. Before a packet decides something important, have a person read it as GitHub shows it.

It does not check choices offered in running text or a code block, a table that was removed from a section that now holds none, or a table cell left blank that takes no choice. Above all, it proves the packet is filled in, not that it is true: "see above", "pending", and "n/a" pass, and only a reader can tell whether they point to real evidence or a section that really does not apply. A ticked decision does not show that its evidence supports it. The reviewer still judges the evidence.

Guard against loops. A stop hook that always blocks traps the agent. Allow one retry and then let the turn end with the failure reported, or let a person override. Some tools pass a flag telling the hook it has already fired once in this turn.

## 7. Rollout

1. Write the rule in prose first and record each violation.
2. Build the hook in report-only mode: log what it would block, block nothing.
3. Review a week of logs for false blocks and for paths it missed.
4. Turn on blocking and add the fixture tests to CI.
5. Re-check coverage whenever the agent gains a tool or the tool updates its hook system.

## 8. Checklist

- [ ] Each enforced rule names the failure it prevents.
- [ ] Fixed allows and denies use permission settings; hooks handle logic.
- [ ] Every path to the same effect is covered or listed as a gap.
- [ ] Safety hooks fail closed where the tool allows it.
- [ ] Block messages say what to do instead.
- [ ] Hooks and permission files are version-controlled and reviewed as security changes.
- [ ] Fixture tests run in CI.
- [ ] A deliberately broken hook makes a fixture fail.
- [ ] Blocks are logged without secrets.
