"""Regression tests for Toolkit 04's tools/template_check.py.

Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HANDBOOK = ROOT / "04-ai-assisted-systems-engineering-handbook"
TOOL = HANDBOOK / "tools" / "template_check.py"
TEMPLATES = HANDBOOK / "templates"
ORDER_TEMPLATE = ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "templates" / "TASK_ORDER_TEMPLATE.md"

# Looks like a secret to the checker; must never appear in any output.
SENTINEL = "SENTINELq7w8e9r0t1y2u3i4o5p6"

COMPLETION = """# Completion Packet

## Status
Complete

## Task ID and lane
T-101, Build

## Objective
Stop the export job from reporting success when it skips records.

## Result
Skipped records now fail the run and are counted in the receipt.

## Files or components changed
jobs/export/run.py, tests/test_export.py

## Behavior changed
A run that skips records reports failed, with the skipped count.

## Behavior intentionally unchanged
Record format and schedule.

## Contracts inspected
contracts/export_record.schema.json

## Validation performed
Full test suite: 212 passed, 0 failed, 0 skipped.

## Validation not performed and why
n/a

## Independent evaluation
Reviewed by a second engineer who did not write or direct the change.

## Generated artifacts
n/a

## Documentation updated / why not
Runbook updated with the new failure state.

## Assumptions
None.

## Risks and limitations
Existing alerts will fire on the next skipped record.

## Promotion state
Ready for review

## Checkpoint logging decision
Status map updated.

## Rollback
Revert the commit.

## Human review required
Yes, before promotion.

## Next action
Promotion review.
"""

BLOCKER = """# Blocker Packet

## Status
Blocked

## Task ID
T-102

## Objective
Rotate the export job's credentials.

## Blocker
The new credential needs approval from the platform owner.

## Why proceeding would be unsafe or unsupported
Rotating without the new credential stops the job.

## Evidence
The approval request is pending in the platform queue.

## Missing artifact, permission, decision, or contract
Approval of the new credential.

## Work completed safely before stopping
The rotation script is written and tested against a dummy secret.

## Files or systems changed
scripts/rotate.py only.

## Current state and rollback
Nothing live changed; delete the script to roll back.

## Recommended resolution
Approve the credential, then run the script.

## Decision needed
Approve or reject the new credential.

## Next action
Wait for the platform owner.
"""

PROMOTION_FILLED = """# Promotion Review

## Change and destination
Export job fix to production.

## Contract gate
- [x] schemas validate
- [x] compatibility is preserved or intentionally versioned

## Functional gate
- [x] acceptance criteria pass
- [x] relevant edge cases pass

## Regression gate
- [x] affected tests pass
- [x] protected behavior remains intact

## Data gate
- [x] no silent loss, duplication, or coercion
- [x] lineage and migration behavior are explicit

## Agent gate
- [x] tools, retries, and stops are bounded
- [x] decisions are observable

## Security gate
- [x] secrets protected
- [x] least privilege preserved
- [x] destructive behavior controlled

## Operations gate
- [x] failures detectable
- [x] logs useful
- [x] recovery and ownership defined

## People gate
n/a: the outcome does not reach people directly.

## Human approval
- [x] approved
- [ ] rejected
- [ ] conditions required

## Decision and evidence
Approved by the service owner; evidence in the completion packet.
"""


def load_tool():
    """template_check.py as a module, so its parts can be called directly."""
    spec = importlib.util.spec_from_file_location("template_check", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(document: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(TOOL), str(document), *args], capture_output=True, text=True, encoding="utf-8"
    )


class TemplateCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_any_character_in_a_path_is_reported(self) -> None:
        """The output is UTF-8 wherever it goes, so a character outside the console's code page cannot stop it."""
        folder = self.dir / ("a" + chr(0x2462))
        folder.mkdir()
        document = folder / "packet.md"
        document.write_text((TEMPLATES / "BLOCKER_PACKET.md").read_text(encoding="utf-8"), encoding="utf-8")
        result = run(document, "--template", str(document))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(chr(0x2462), result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_untouched_templates_pass_draft_and_fail_complete(self) -> None:
        for template in sorted(TEMPLATES.glob("*.md")) + [ORDER_TEMPLATE]:
            with self.subTest(template=template.name):
                self.assertEqual(run(template, "--template", str(template)).returncode, 0)
                self.assertEqual(run(template, "--template", str(template), "--complete").returncode, 1)

    def test_untouched_completion_packet_reports_every_gap(self) -> None:
        result = json.loads(run(TEMPLATES / "COMPLETION_PACKET.md", "--complete", "--json").stdout)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["missing"]), 0)
        self.assertEqual(len(result["empty"]), 18)
        self.assertEqual(sorted(result["unchanged_from_template"]), ["Promotion state", "Status"])

    def test_filled_completion_packet_passes_complete(self) -> None:
        result = run(self.write("done.md", COMPLETION), "--complete")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_documented_blocker_passes_complete(self) -> None:
        result = run(self.write("blocked.md", BLOCKER), "--complete")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_undecided_status_fails_complete(self) -> None:
        text = COMPLETION.replace("## Status\nComplete", "## Status\nComplete / Blocked")
        result = json.loads(run(self.write("undecided.md", text), "--complete", "--json").stdout)
        self.assertFalse(result["ok"])
        self.assertIn("Status", result["unchanged_from_template"])

    def test_missing_section_fails_both_modes(self) -> None:
        text = COMPLETION.replace("## Rollback\nRevert the commit.\n\n", "")
        path = self.write("missing.md", text)
        self.assertEqual(run(path).returncode, 1)
        self.assertEqual(run(path, "--complete").returncode, 1)

    def test_promotion_review_needs_a_recorded_decision(self) -> None:
        self.assertEqual(run(self.write("approved.md", PROMOTION_FILLED), "--complete").returncode, 0)
        undecided = PROMOTION_FILLED.replace("- [x] approved", "- [ ] approved")
        result = json.loads(run(self.write("no_decision.md", undecided), "--complete", "--json").stdout)
        self.assertFalse(result["ok"])
        self.assertIn("Human approval", result["nothing_ticked"])

    def test_decision_needs_exactly_one_tick(self) -> None:
        conditions = PROMOTION_FILLED.replace("- [x] approved", "- [ ] approved").replace(
            "- [ ] conditions required", "- [x] conditions required"
        )
        self.assertEqual(run(self.write("conditions.md", conditions), "--complete").returncode, 0)
        both = PROMOTION_FILLED.replace("- [ ] rejected", "- [x] rejected")
        unrelated = PROMOTION_FILLED.replace("- [x] approved", "- [ ] approved").replace(
            "- [ ] conditions required", "- [ ] conditions required\n- [x] I read the packet"
        )
        twice = PROMOTION_FILLED.replace("- [x] approved", "- [x] approved\n- [x] approved")
        for name, text in (("both", both), ("unrelated", unrelated), ("twice", twice)):
            with self.subTest(case=name):
                path = self.write(f"{name}.md", text)
                result = json.loads(run(path, "--complete", "--json").stdout)
                self.assertFalse(result["ok"])
                self.assertEqual(result["not_exactly_one_ticked"], ["Human approval"])
                self.assertEqual(run(path).returncode, 0)  # draft mode only warns

    def test_comment_alone_is_not_content(self) -> None:
        text = PROMOTION_FILLED.replace(
            "- [x] approved\n- [ ] rejected\n- [ ] conditions required", "<!-- approved,\nsee the thread -->"
        )
        result = json.loads(run(self.write("comment.md", text), "--complete", "--json").stdout)
        self.assertFalse(result["ok"])
        self.assertEqual(result["empty"], ["Human approval"])

    def test_a_code_block_is_an_example_not_a_section_or_a_decision(self) -> None:
        """A heading, a tick, or a choice in a code block is an example; the block ends only at a fence like its own."""
        gate = "## Functional gate\n- [x] acceptance criteria pass\n- [x] relevant edge cases pass\n"
        # A fence with words after it closes nothing, so ```python inside a ``` block is code.
        for opener, inner in (("```text", ""), ("~~~text", ""), ("````text", "```\n"), ("~~~text", "```\n"),
                              ("````", "~~~\n"), ("```text", "```python\n"), ("~~~~", "~~~\n")):
            with self.subTest(opener=opener, inner=inner):
                closer = re.match(r"[`~]+", opener).group(0)
                sample = f"{opener}\n{inner}{gate}{closer}\n\n## Sample\n"
                text = PROMOTION_FILLED.replace("## Functional gate\n", sample)
                result = json.loads(run(self.write("fenced.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], ["Functional gate"], result)
        approval = "- [x] approved\n- [ ] rejected\n- [ ] conditions required"
        for written, key in (("```\n- [x] approved\n```\n" + approval.replace("[x]", "[ ]"), "nothing_ticked"),
                             ("```\n- [x] rejected\n```\n" + approval, None),
                             ("- [ ] approved\n- [ ] rejected\n- [ ] conditions required\n```\n- [x] approved\n```",
                              "nothing_ticked")):
            with self.subTest(written=written):
                text = PROMOTION_FILLED.replace(approval, written)
                result = json.loads(run(self.write("ticks.md", text), "--complete", "--json").stdout)
                if key is None:  # the example's tick is not counted with the real one
                    self.assertTrue(result["ok"], result)
                else:
                    self.assertEqual(result[key], ["Human approval"], result)
        status = COMPLETION.replace("## Status\nComplete", "## Status\n```\nComplete\n```\nbanana")
        result = json.loads(run(self.write("choice.md", status), "--complete", "--json").stdout)
        self.assertEqual(result["not_a_listed_choice"], ["Status"], result)
        # A ``` line whose words hold a ` opens no block, so the gate after it is read.
        text = PROMOTION_FILLED.replace("Export job fix to production.\n", "Export job fix to production.\n``` a`b\n")
        result = json.loads(run(self.write("tick.md", text), "--complete", "--json").stdout)
        self.assertEqual(result["missing"], [], result)

    def test_a_packet_wrapped_in_one_code_block_is_read_as_if_it_were_not(self) -> None:
        for fence in ("```", "~~~", "````"):
            with self.subTest(fence=fence):
                result = json.loads(run(self.write("wrapped.md", f"{fence}\n{COMPLETION}{fence}\n"), "--complete",
                                        "--json").stdout)
                self.assertTrue(result["ok"], result)
                # A blank line before the wrapper is not text, so the fence after it still wraps the packet.
                result = json.loads(run(self.write("blank.md", f"\n{fence}\n{COMPLETION}{fence}\n"), "--complete",
                                        "--json").stdout)
                self.assertTrue(result["ok"], result)
                inner = COMPLETION.replace("Revert the commit.", "```\ngit revert HEAD\n```")
                result = json.loads(run(self.write("inner.md", f"````\n{inner}````\n"), "--complete", "--json").stdout)
                self.assertTrue(result["ok"], result)
                # A fence that closes before the packet's last text wraps only its start, so that is an example, and
                # the sections in it are missing, while the one written after it is read.
                head, tail = COMPLETION.split("## Rollback\n")
                result = json.loads(run(self.write("after.md", f"{fence}\n{head}{fence}\n\n## Rollback\n{tail}"),
                                        "--template", str(TEMPLATES / "COMPLETION_PACKET.md"), "--complete",
                                        "--json").stdout)
                self.assertIn("Status", result["missing"], result)
                self.assertNotIn("Rollback", result["missing"], result)
                for changed, key in ((COMPLETION.replace("Revert the commit.", "TBD"), "placeholders"),
                                     (COMPLETION.replace("## Rollback\nRevert the commit.\n", ""), "missing"),
                                     (COMPLETION.replace("Revert the commit.", "<!-- Revert the commit. -->"),
                                      "empty")):
                    result = json.loads(run(self.write("changed.md", f"{fence}\n{changed}{fence}\n"), "--complete",
                                            "--json").stdout)
                    self.assertEqual(result[key], ["Rollback"], result)

    def test_a_comment_inside_a_code_block_is_content(self) -> None:
        text = COMPLETION.replace("Revert the commit.", "```html\n<!-- the banner partial -->\n```")
        result = json.loads(run(self.write("code.md", text), "--complete", "--json").stdout)
        self.assertTrue(result["ok"], result)
        unclosed = COMPLETION.replace("Revert the commit.", "<!-- Revert the commit.")
        result = json.loads(run(self.write("unclosed.md", unclosed), "--complete", "--json").stdout)
        self.assertFalse(result["ok"])
        self.assertIn("Rollback", result["empty"])

    def test_a_fence_or_a_heading_counts_only_where_markdown_reads_one(self) -> None:
        """A fence or a heading starts at most three spaces in, and a block closes only at a fence of its own kind, at
        least as long, with nothing after it but spaces and tabs; four spaces, a tab, or a no-break space make it text."""
        nbsp = chr(0xA0)
        # Inside a ~~~ block, none of these closes it, so the heading after it is the example's, not a section.
        for line in ("    ~~~", "\t~~~", "  \t~~~", nbsp + "~~~", "~~~" + nbsp, "~~~ x", "```", "~~"):
            with self.subTest(inside=line):
                sample = f"~~~text\n{line}\n## Functional gate\n~~~\n\n## Sample\n"
                text = PROMOTION_FILLED.replace("## Functional gate\n", sample)
                result = json.loads(run(self.write("fenced.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], ["Functional gate"], result)
        # Each of these closes it, so the heading after it is a section.
        for line in ("~~~", " ~~~", "   ~~~", "~~~~", "~~~  ", "~~~\t", "~~~ \t "):
            with self.subTest(closer=line):
                sample = f"~~~text\nexample\n{line}\n## Functional gate\n"
                text = PROMOTION_FILLED.replace("## Functional gate\n", sample)
                result = json.loads(run(self.write("fenced.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], [], result)
        # Outside a block, such a line opens none, so the heading after it is a section.
        for line in ("    ~~~", "\t~~~", nbsp + "~~~"):
            with self.subTest(opener=line):
                text = PROMOTION_FILLED.replace("## Functional gate\n", f"{line}\n## Functional gate\n")
                result = json.loads(run(self.write("fenced.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], [], result)
        # A heading four spaces or a tab in, or with a no-break space, starts no section; three spaces in it does.
        for heading, missing in (("    ## Functional gate", ["Functional gate"]), ("\t## Functional gate", ["Functional gate"]),
                                 (nbsp + "## Functional gate", ["Functional gate"]),
                                 ("##" + nbsp + "Functional gate", ["Functional gate"]),
                                 ("   ## Functional gate", []), ("##\tFunctional gate", [])):
            with self.subTest(heading=heading):
                text = PROMOTION_FILLED.replace("## Functional gate\n", heading + "\n")
                result = json.loads(run(self.write("heading.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], missing, result)
        # So does a label.
        for label, missing in (("    Rollback: Revert the commit.", ["Rollback"]), ("\tRollback: Revert the commit.", ["Rollback"]),
                               ("   Rollback: Revert the commit.", [])):
            with self.subTest(label=label):
                text = COMPLETION.replace("## Rollback\nRevert the commit.", label)
                result = json.loads(run(self.write("label.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], missing, result)

    def test_code_is_shown_as_written_not_read_as_a_decision(self) -> None:
        """A choice list or a placeholder in a code block is an example, and a comment marker in `code` hides nothing."""
        for name, text in (
            ("fenced choices", COMPLETION.replace("## Status\nComplete", "## Status\nComplete\n```\nComplete / Blocked\n```")),
            ("fenced placeholder", COMPLETION.replace("Revert the commit.", "Revert the commit:\n```\nTBD\n```")),
            ("only code", COMPLETION.replace("Revert the commit.", "```\nTBD\n```")),
            ("marker in code", COMPLETION.replace("Revert the commit.", "Revert the commit; the page keeps its `<!--` marker.")),
            ("marker in long code", COMPLETION.replace("Revert the commit.", "Revert the commit; ``a ` <!-- b`` stays.")),
            ("escaped marker", COMPLETION.replace("Revert the commit.", "Revert the commit; \\<!-- is shown as written.")),
        ):
            with self.subTest(case=name):
                result = json.loads(run(self.write("code.md", text), "--complete", "--json").stdout)
                self.assertTrue(result["ok"], result)
        # A comment that starts before the code hides it, and a section that holds only that is empty.
        text = COMPLETION.replace("Revert the commit.", "<!-- Revert the `commit`. -->")
        result = json.loads(run(self.write("hidden.md", text), "--complete", "--json").stdout)
        self.assertEqual(result["empty"], ["Rollback"], result)

    def test_fences_say_what_each_line_is(self) -> None:
        """Line by line: a fence before the first text wraps the document, once, and every other fence opens a block."""
        tool = load_tool()

        def kinds(lines: list[str], wrapper: bool) -> list[str]:
            fences = tool.Fences(wrapper=wrapper)
            return [fences.read(line) for line in lines]

        # Without a wrapper, the first fence opens a block.
        self.assertEqual(kinds(["```", "## x", "```", "## y"], False), ["fence", "code", "fence", "text"])
        # With one, a blank line before it is not text, and the next fence, even right after it, opens a block.
        self.assertEqual(kinds(["", "````", "```", "## x", "```", "## y", "````", "## z"], True),
                         ["text", "fence", "fence", "code", "fence", "text", "fence", "text"])
        # Once the wrapper closes, a fence like it opens a block, not a second wrapper.
        self.assertEqual(kinds(["```", "# T", "```", "```", "## x", "```", "## y"], True),
                         ["fence", "text", "fence", "fence", "code", "fence", "text"])
        # After the first text, a fence opens a block.
        self.assertEqual(kinds(["# T", "```", "## x"], True), ["text", "fence", "code"])
        # A fence wraps the document only when it closes after the last line of text, or never; blank lines, spaces
        # only included, are not text.
        for lines, whole in ((["```", "# T", "```"], True), (["", "   ", "~~~", "# T", "## x", "~~~", "", " "], True),
                             (["```", "# T"], True), (["```", "# T", "```", "## x"], False),
                             (["```", "# T", "```", "", "<!-- -->"], False), (["# T", "```", "x", "```"], False),
                             ([], False), (["# T"], False)):
            with self.subTest(lines=lines):
                self.assertEqual(tool.wraps(lines), whole)

    def test_a_fence_around_only_the_start_of_a_packet_is_an_example(self) -> None:
        """A fence that closes before the packet's last text is a code block like any other, so the title, a section,
        or a decision inside it is an example and stands in for nothing the packet lacks."""
        # The title, the Human approval heading, and its tick are fenced; the gates follow, outside the fence.
        approval = "## Human approval\n- [x] approved\n- [ ] rejected\n- [ ] conditions required\n"
        gates, decision = PROMOTION_FILLED.split("## Human approval\n")[0], PROMOTION_FILLED.split(approval)[1]
        text = f"~~~\n# Promotion Review\n\n{approval}~~~\n\n{gates.split(chr(10), 2)[2]}{decision}"
        result = json.loads(run(self.write("prefix.md", text), "--template", str(TEMPLATES / "PROMOTION_REVIEW.md"),
                                "--complete", "--json").stdout)
        self.assertEqual(result["missing"], ["Human approval"], result)
        # The packet's start fenced, with its Status: the Status is missing, the sections after the fence are read.
        head, tail = COMPLETION.split("## Task ID and lane\n")
        result = json.loads(run(self.write("start.md", f"~~~\n{head}~~~\n\n## Task ID and lane\n{tail}"),
                                "--template", str(TEMPLATES / "COMPLETION_PACKET.md"), "--complete", "--json").stdout)
        self.assertEqual(result["missing"], ["Status"], result)
        # A comment marker in such a block is example text, so it starts no comment that would run over the packet.
        result = json.loads(run(self.write("marker.md", "~~~\n<!-- an example\n~~~\n\n" + COMPLETION), "--complete",
                                "--json").stdout)
        self.assertTrue(result["ok"], result)

    def test_a_line_four_spaces_in_is_not_a_decision(self) -> None:
        """Markdown may read a line four spaces or a tab in as code, so a tick, a choice, or a table row there decides
        nothing; a placeholder there still fails."""
        approval = "- [x] approved\n- [ ] rejected\n- [ ] conditions required"
        unticked = approval.replace("[x]", "[ ]")
        for written, key in ((f"{unticked}\n\n    - [x] approved", "nothing_ticked"),
                             (f"{unticked}\n\n\t- [x] approved", "nothing_ticked"),
                             ("\n    - [x] approved\n", "not_exactly_one_ticked")):
            with self.subTest(written=written):
                text = PROMOTION_FILLED.replace(approval, written)
                result = json.loads(run(self.write("indented.md", text), "--complete", "--json").stdout)
                self.assertEqual(result[key], ["Human approval"], result)
        for status, key in (("\n    Complete", "not_a_listed_choice"), ("\n\tComplete", "not_a_listed_choice"),
                            ("   Complete", None)):
            with self.subTest(status=status):
                text = COMPLETION.replace("## Status\nComplete", f"## Status\n{status}")
                result = json.loads(run(self.write("status.md", text), "--complete", "--json").stdout)
                if key is None:
                    self.assertTrue(result["ok"], result)
                else:
                    self.assertEqual(result[key], ["Status"], result)
        text = COMPLETION.replace("Revert the commit.", "Revert the commit.\n\n    TBD")
        result = json.loads(run(self.write("placeholder.md", text), "--complete", "--json").stdout)
        self.assertEqual(result["placeholders"], ["Rollback"], result)

    def test_a_placeholder_or_a_choice_is_read_as_markdown_shows_it(self) -> None:
        """Code of any length is an example; backticks a backslash escapes are shown as written; a link is its text."""
        for rollback, key in (("See \\`literal TBD\\` here.", "placeholders"), ("See ``TBD`` here.", None),
                              ("See ```TBD``` here.", None), ("See [sample](TBD).", None),
                              ("See [TBD](sample).", "placeholders"), ("See \\[x](TBD).", "placeholders"),
                              ("`TBD`", "placeholders"), ("See `a` TBD `b`.", "placeholders")):
            with self.subTest(rollback=rollback):
                text = COMPLETION.replace("Revert the commit.", rollback)
                result = json.loads(run(self.write("rollback.md", text), "--complete", "--json").stdout)
                if key is None:
                    self.assertTrue(result["ok"], result)
                else:
                    self.assertEqual(result[key], ["Rollback"], result)
        # A link is its text, so [Complete](Blocked) reads as Complete, but a choice must be plain words.
        tool = load_tool()
        result = json.loads(run(self.write("status.md", COMPLETION.replace("## Status\nComplete", "## Status\n"
                                                                           "[Complete](Blocked)")), "--complete",
                                "--json").stdout)
        self.assertEqual((result["not_a_listed_choice"], result["not_plain"]), ([], [f"Status: {tool.CHOICE_PROBLEM}"]))
        for status, key in (("Complete\n\nAn example: `Complete / Blocked`.", None),
                            ("`Complete`", "not_a_listed_choice"), ("Complete / Blocked", "unchanged_from_template"),
                            ("[Complete](x) / [Blocked](y)", "unchanged_from_template"),
                            ("`Complete` / `Blocked`", "not_a_listed_choice"),
                            ("Complete \\/ Blocked", "unchanged_from_template")):
            with self.subTest(status=status):
                text = COMPLETION.replace("## Status\nComplete", f"## Status\n{status}")
                result = json.loads(run(self.write("status.md", text), "--complete", "--json").stdout)
                if key is None:
                    self.assertTrue(result["ok"], result)
                else:
                    self.assertEqual(result[key], ["Status"], result)
        for line, words in (("a ``b`` c", "a c"), ("a \\`b\\` c", "a `b` c"), ("[x](TBD) y", "x y"),
                            ("\\[x](y) z", "[x](y) z"), ("a `b c", "a `b c"), ("``a`b`` c", "c")):
            with self.subTest(line=line):
                self.assertEqual(" ".join(tool.shown_text(line).split()), words)
        # A comment marker counts outside code only, wherever code starts and however long its backticks are.
        for line, start in (("`<!--x-->``", 1), ("x<!--y-->", 1), ("`a``b<!--x-->`", -1), ("``a`<!--x-->``", -1),
                            ("\\`<!--x-->`", 2), ("`a` <!--x-->", 4)):
            with self.subTest(line=line):
                self.assertEqual(tool.comment_start(line), start)

    def completed(self, text: str, template: str | None = None) -> dict:
        """What --complete --json reports of a document, from the tool's own check."""
        tool = load_tool()
        path = self.dir / "packet.md"
        path.write_bytes(text.encode("utf-8"))
        return tool.check(path, TEMPLATES / template if template else None, tool.DEFAULT_TEMPLATE_DIR, complete=True)

    def test_a_wrapper_is_decided_once_and_closes_at_its_first_close(self) -> None:
        """Whether a packet is wrapped in one code block is decided once, as Markdown shows the document: the block
        closes at the first fence that can close it, a comment after it is not text, and two blocks one after the
        other are two examples, whatever their fences hold."""
        promotion = PROMOTION_FILLED.replace("- [x] approved", "<!--\n- [x] approved\n-->")
        completion = COMPLETION.replace("Revert the commit.", "<!-- Revert the commit. -->")
        for text, key, section in ((f"~~~\n{promotion}~~~\n<!-- footer -->\n", "nothing_ticked", "Human approval"),
                                   (f"~~~\n{promotion}~~~\n", "nothing_ticked", "Human approval"),
                                   (f"~~~\n{completion}~~~\n<!-- footer -->\n", "empty", "Rollback"),
                                   (f"```\n{completion}```\n\n<!--\nnote\n-->\n", "empty", "Rollback")):
            with self.subTest(text=text[-30:]):
                self.assertEqual(self.completed(text)[key], [section])
        # A fence of the other character, or a shorter one, inside the wrapper closes nothing.
        for inner, outer in (("~~~", "```"), ("```", "~~~"), ("```", "````"), ("~~~", "~~~~")):
            text = COMPLETION.replace("Revert the commit.", f"{inner}\nRevert the commit.\n{inner}")
            with self.subTest(inner=inner, outer=outer):
                self.assertTrue(self.completed(f"{outer}\n{text}{outer}\n")["ok"])
        # Two examples, one after the other, supply no section, even when each holds the other's fence.
        at = COMPLETION.index("## Task ID and lane")
        for split in (f"~~~\n{COMPLETION[:at]}```\n~~~\n\n```\n\n{COMPLETION[at:]}\n```\n\nEnd.\n",
                      f"~~~\n{COMPLETION[:at]}~~~\n~~~\n{COMPLETION[at:]}~~~\n",
                      f"~~~\n{COMPLETION}~~~\n\n~~~\n~~~\n"):
            with self.subTest(split=split[-20:]):
                result = self.completed(split, "COMPLETION_PACKET.md")
                self.assertIn("Status", result["missing"], result)
                self.assertIn("Rollback", result["missing"], result)
        tool = load_tool()
        for lines, wrapped in ((["~~~", "a", "~~~"], True), (["", "~~~", "a"], True), (["~~~", "a", "~~~", "b"], False),
                               (["~~~", "```", "a", "```", "~~~"], True), (["~~~", "a", "~~~", "~~~", "b", "~~~"], False),
                               (["```", "a", "````"], True), (["````", "a", "```", "b"], True), (["a", "~~~"], False),
                               (["```", "a", "````", "b"], False), (["~~~", "a", "  ~~~  ", "b"], False),
                               (["```x`", "a", "```"], False), (["~~~", "a", "~~~ x"], True)):
            with self.subTest(lines=lines):
                self.assertEqual(tool.wraps(lines), wrapped)
        self.assertFalse(tool.wrapped("~~~\na\n~~~\n<!-- x -->\nb\n"))
        self.assertTrue(tool.wrapped("~~~\na\n~~~\n<!-- x -->\n"))

    def test_a_link_is_its_text_whatever_its_path_or_title_holds(self) -> None:
        """A link's path and title are not shown, so a backtick there opens no code and a word there is no choice or
        placeholder; a path may hold balanced parentheses or be written in angle brackets, as in Markdown."""
        for rollback, key in (("See [sample](a`) TBD and `end.", "placeholders"),
                              ('See [sample](TBD "notes").', None), ("See [sample](TBD 'notes').", None),
                              ("See [sample](TBD (notes)).", None), ("See [sample](nested(a)/TBD) here.", None),
                              ("See [sample](<a TBD>) here.", None), ('See [TBD](sample "notes").', "placeholders"),
                              ("See [a [b] c](TBD) here.", None), ("See [a `]` c](TBD) here.", None),
                              ("See [sample](a(b) TBD.", "placeholders"), ("See [sample] (TBD).", "placeholders"),
                              ("See ![TBD](sample.png) here.", None), ("See [![x](TBD.png)](TBD) here.", None)):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertEqual(result["placeholders"] if key else result["ok"], ["Rollback"] if key else True, result)
        for status, key in (("Complete [note](a`) / Blocked `", "not_a_listed_choice"),
                            ("![Complete](img.png)", "not_a_listed_choice")):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertEqual(result[key], ["Status"], result)
        # Each of these reads as Complete, since a link is its text, its path and title unread, and emphasis marks are
        # dropped; but a choice must be one line of plain words, so --complete refuses each.
        problem = f"Status: {load_tool().CHOICE_PROBLEM}"
        for status in ('[Complete](Blocked "notes")', "[Complete](a(Blocked)b)", "[Complete](memo 'Blocked')",
                       "Com**plete**", "[Complete\nnow](memo)"):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertEqual((result["not_a_listed_choice"], result["not_plain"]), ([], [problem]), result)

    def test_a_paragraph_is_read_across_its_lines(self) -> None:
        """A link may run from one line of a paragraph to the next, as in Markdown, but not past a blank line, a rule,
        or a heading's underline, or into a line that starts a block of its own, such as a list item or a heading.
        Code is read as code only on one line: code that runs over lines does not hide a placeholder, and --complete
        refuses it."""
        for rollback, key in (("See [sample\ntext](TBD).", None), ("See `example\nTBD` here.", "placeholders"),
                              ("See `example\n\nTBD` here.", "placeholders"), ("See [sample\n\ntext](TBD).", "placeholders"),
                              ("- See `a\n- TBD` here.", "placeholders"), ("See `a\n> TBD` here.", "placeholders"),
                              ("See [a\nb\nc](TBD).", None), ("Revert.\n\n`sample\nTBD` here.", "placeholders"),
                              ("T**B**D", "placeholders"), ("See T**B**D here.", "placeholders"), ("See T*B*D.", "placeholders"),
                              ("See T~~B~~D.", "placeholders"), ("See T\\*\\*B\\*\\*D.", "placeholders"),
                              ("See [a\n***\nb](TBD).", "placeholders"), ("See [a\n---\nb](TBD).", "placeholders"),
                              ("See [a\n=\nb](TBD).", "placeholders"), ("See [a\n_ _ _\nb](TBD).", "placeholders")):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertEqual(result["placeholders"] if key else result["ok"], ["Rollback"] if key else True, result)
        tool = load_tool()
        # A path with a space is no link unless a title follows, so a backtick after the space may open code.
        for line, words in (("a [b](c`d) e`", "a b e`"), ("a [b](c `d) e`", "a [b](c"), ("![x](y) z", "z"),
                            ("[a [b] c](d)", "a [b] c"), ('[a](b "c") d', "a d"), ("T**B**D", "TBD"),
                            ("a\\*b", "a*b"), ("`a` b", "b"),
                            ("[a](b(c)d) e", "a e"), ("[a](<b c>) d", "a d"), ("[a`]`](b)", "a"),
                            ("[a](b", "[a](b"), ("a](b) c", "a](b) c"), ("[a]\\(b)", "[a](b)"), ("x_y_z", "x_y_z"),
                            ("_x_ y", "x y"), ("x__y__", "x__y"), ("~~x~~", "x")):
            with self.subTest(line=line):
                self.assertEqual(" ".join(tool.inline_text(line).split()), words)
        # Every line keeps its place: what follows a link that runs over lines is read where it ends; code closes only
        # on its own line, and a rule or a heading's underline is read alone.
        for lines, shown in ((["a `b", "c` d", "", "e"], ["a `b", "c` d", "", "e"]),
                             (["a [b](c", "'t') d", "Status: x"], ["a b", "d", "Status: x"]),
                             (["a ![b", "c](d) e", "f"], ["a", "e", "f"]), (["a `b", "- c` d"], ["a `b", "- c` d"]),
                             (["[a", "***", "b](c)"], ["[a", "", "b](c)"]), (["[a", "--", "b](c)"], ["[a", "--", "b](c)"]),
                             (["[a", "b](c)", "==="], ["a", "b", "==="])):
            with self.subTest(lines=lines):
                self.assertEqual([" ".join(line.split()) for line in tool.shown_lines(lines)], shown)
        result = self.completed(COMPLETION.replace("## Status\nComplete", "## Status\nCom_plete"))
        self.assertEqual(result["not_a_listed_choice"], ["Status"], result)
        # Code that runs onto the next line is no code here, and --complete refuses it, on each of its lines, and the
        # choice beside it.
        result = self.completed(COMPLETION.replace("## Status\nComplete", "## Status\nComplete `Blocked\nnote` here."))
        self.assertEqual(result["not_plain"], [f"line 4: {tool.LOOSE_TICK}", f"line 5: {tool.LOOSE_TICK}",
                                               f"Status: {tool.CHOICE_PROBLEM}"], result)

    def test_what_markdown_shows_is_read_exactly(self) -> None:
        """Escapes, empty and spaced link text, code beside a word, and an unclosed run of backticks are each read as
        Markdown shows them."""
        for rollback, key in (("See \\\\[sample](TBD) here.", None), ("See [a\\]b](TBD) here.", None),
                              ("See [a b](TBD) here.", None), ("See T`x`BD here.", None),
                              ("See ``TBD` here.", "placeholders"),
                              ("See ```TBD`` here.", "placeholders"), ("See \\\\`TBD` here.", None),
                              ("See \\`TBD\\` here.", "placeholders")):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertEqual(result["placeholders"] if key else result["ok"], ["Rollback"] if key else True, result)
        tool = load_tool()
        for line, words in (("\\\\[sample](memo)", "\\sample"), ("[Complete]()", "Complete"), ("T`x`BD", "T BD"),
                            ("``TBD` x", "``TBD` x"), ("[a\\]b](c)", "a]b"), ("\\\\`a` b", "\\ b")):
            with self.subTest(line=line):
                self.assertEqual(" ".join(tool.inline_text(line).split()), words)
        # After a blank line, a line indented as code decides nothing, so the choice stands. Right after the choice,
        # GitHub shows it as part of the choice's paragraph, so it is refused, as a link is.
        result = self.completed(COMPLETION.replace("## Status\nComplete", "## Status\nComplete\n\n    Complete / Blocked"))
        self.assertTrue(result["ok"], result)
        for status in ("[Complete]()", "Complete\n \tComplete / Blocked", "Complete\n    Complete / Blocked"):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertEqual(result["not_plain"], [f"Status: {tool.CHOICE_PROBLEM}"], result)
        # A tick one to three spaces and a tab in is code, so it ticks nothing.
        result = self.completed(PROMOTION_FILLED.replace("- [x] approved", " \t- [x] approved"))
        self.assertFalse(result["ok"], result)

    def test_a_table_in_an_example_above_the_first_section_is_not_read(self) -> None:
        """Above the first section, a table in a code block that does not wrap the whole document is an example, so a
        value in it is not read as the document's, while the live table after it is."""
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        title, rest = filled.split("\n", 1)
        example = rest.split("\n## ", 1)[0].replace("| Build |", "| Sometimes |")
        self.assertIn("Sometimes", example)
        text = f"~~~\n{title}\n{example}\n~~~\n\n{filled}"
        result = self.completed(text, "TASK_CONTRACT.md")
        self.assertEqual(result["not_a_listed_choice"], [], result)
        # The same example row, live, is read.
        result = self.completed(filled.replace("| Build |", "| Sometimes |"), "TASK_CONTRACT.md")
        self.assertEqual(result["not_a_listed_choice"], ["Lane"], result)

    def test_only_a_box_github_shows_is_a_tick(self) -> None:
        """A tick counts only in a task list item GitHub shows with a box: at most three spaces in, -, *, or +, one to
        four spaces or a tab, [x] or [X], and a space or tab before a label outside code that is not an image. In a
        decision checklist, --complete takes only - [x] label, at the start of its line, with a label in plain words,
        and refuses every other form, read as a tick or not."""
        nbsp = chr(0xA0)
        problem = f"Human approval: {load_tool().TICK_PROBLEM}"
        for written in ("-     [x] approved", "- [x]approved", "- [x] `approved`", "- [x] ![approved](sample)",
                        f"{nbsp}- [x] approved", f"-{nbsp}[x] approved", f"- [x]{nbsp}approved", "-[x] approved",
                        "- [x ] approved", "- [*] approved"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertFalse(result["ok"], result)
                self.assertIn("Human approval", result["not_exactly_one_ticked"] + result["nothing_ticked"], result)
        # Read as a tick, as GitHub shows one, but not written as - [x] label.
        for written in ("* [x] approved", "+ [X] approved", "-    [x] approved", "-\t[x] approved", "- [x]\tapproved",
                        "- [x] [approved](memo)", "- [x] **approved**", "-  [x] approved"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertEqual((result["not_exactly_one_ticked"], result["not_plain"]), ([], [problem]), result)
        for written in (" - [x] approved", "   - [x] approved"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertEqual((result["not_exactly_one_ticked"], result["not_plain"][0]), ([], problem), result)
        for written in ("- [x] approved", "- [X] approved", "- [x]   approved", "- [x] approved  "):
            with self.subTest(written=written):
                self.assertTrue(self.completed(PROMOTION_FILLED.replace("- [x] approved", written))["ok"])

    def test_a_choice_is_one_line_of_plain_words(self) -> None:
        """--complete takes a choice only as one line of plain words with nothing else in its paragraph, so it is read
        exactly as GitHub shows it; any other form is refused, with how to write it, and draft mode only warns."""
        tool = load_tool()
        problem = f"Status: {tool.CHOICE_PROBLEM}"
        for status in ("Complete", "   Complete", "Complete  ", "Partially Complete: two of the three exports are fixed.",
                       "Blocked (waiting for the vendor)", "Complete, see #12 and @lead's note; 100% done!",
                       f"Complete {chr(0x2014)} merged", "Complete\n```\nsample\n```", "Complete\n## Notes",
                       "Complete\n\nMore.", "Complete\n<!-- note -->\nMore.", "\n\nComplete"):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertTrue(result["ok"], result)
        for status in ("Com**plete**", "Com\\plete", "Com~plete", "Com*plete", "_Complete", "Complete\tnow",
                       f"Complete{chr(0xA0)}now", f"Complete{chr(0x200B)}", "Complete &amp; merged", "Complete & merged",
                       "- Complete", "> Complete", "# Complete", "Complete $5", "Complete\nnow", "Complete /\nBlocked",
                       "Complete\n/ Blocked", "Complete\n    / Blocked", "Complete\n===", "Complete\n---",
                       "Complete [note](a\n\"t\") / Blocked", "Complete ![x](a\n\"t\") / Blocked",
                       "Complete <https://example.com/`a> / Blocked `", "![Complete](a(b(c)))",
                       "![Complete][id]\n\n[id]: memo"):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertFalse(result["ok"], result)
                self.assertIn(problem, result["not_plain"])
        # In label form, the next section's label may follow the choice; a line four spaces in between the label and
        # the choice joins the label's paragraph, as GitHub shows it, so it is refused.
        labels = COMPLETION.replace("## Status\nComplete\n\n## Task ID and lane\nT-101", "Status: Complete\n"
                                    "Task ID and lane: T-101")
        self.assertTrue(self.completed(labels)["ok"])
        for written in ("Status:\n    Blocked\nComplete", "Status:\n\tBlocked\n\nComplete", f"Status:{chr(0xA0)}Complete"):
            with self.subTest(written=written):
                result = self.completed(COMPLETION.replace("## Status\nComplete", written))
                self.assertIn(problem, result["not_plain"], result)
        path = self.write("draft.md", COMPLETION.replace("## Status\nComplete", "## Status\nCom**plete**"))
        result = run(path)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn(f"WARN  not read for certain as GitHub shows it: {problem}", result.stdout)
        self.assertIn(f"FAIL  not read for certain as GitHub shows it: {problem}", run(path, "--complete").stdout)

    def test_a_decision_is_ticked_only_in_plain_items(self) -> None:
        """In a decision checklist, --complete refuses a box written in any form but - [x] label, wherever it is in
        the section: numbered, quoted, in a comment or after one, in HTML, on the section's label line, or with a line
        after it that GitHub joins to its label."""
        tool = load_tool()
        problem = f"Human approval: {tool.TICK_PROBLEM}"
        for written, item in (("- [x] approved\n1. [x] rejected", problem), ("- [x] approved\n1) [x] rejected", problem),
                              ("- [x] approved\n\n* [ ] rejected", problem), ("- [x] approved\n\n- [\t] other", problem),
                              ("- [x] approved\n> - [x] rejected", problem), ("- [x] approved\n- \t[x] rejected", problem),
                              ("- [x] approved\n-  \t[x] rejected", problem), ("- [x] approved\n  / rejected", problem),
                              ("- [x] approved\nnot really", problem), ("- [x] approved\n===", problem),
                              ("- [x] app\\roved", problem), ("1. [x] approved", problem),
                              ("<!--\n- [x] rejected\n-->\n- [x] approved", problem),
                              ("- [x] approved <!-- note -->", problem), ("<!-- -->- [x] approved", problem),
                              ("- [x] [[approved](a)](/ rejected)", problem), ("- [x] `approved\n`", problem),
                              ("- [x] ![approved\n](a.png)", problem),
                              ("- [x] approved\n- [x] [rejected](memo\n  \"sample\")", problem),
                              ("See [x](memo).\n- [x] approved", problem),
                              ("- ~~~\n  - [x] approved", f"line 40: {tool.CONTAINED_PROBLEM}"),
                              ("- ```\n  - [x] approved", f"line 40: {tool.CONTAINED_PROBLEM}"),
                              ("<pre>\n- [x] approved\n</pre>", f"line 40: {tool.HTML_PROBLEM}")):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertFalse(result["ok"], result)
                self.assertIn(item, result["not_plain"])
        # On the section's label line, with a space or a no-break space after the colon, a box is no tick, as GitHub
        # shows it: the line is a sentence. The no-break space is refused as well.
        for space, more in ((" ", []), (chr(0xA0), [f"line 39: {tool.SPACING_PROBLEM}"])):
            with self.subTest(space=repr(space)):
                result = self.completed(PROMOTION_FILLED.replace("## Human approval\n- [x] approved",
                                                                 f"Human approval:{space}- [x] approved"))
                self.assertEqual((result["not_exactly_one_ticked"], sorted(result["not_plain"])),
                                 (["Human approval"], sorted([problem] + more)))
        # A heading, a fence, a comment alone on its line, or a blank line may follow the last item; a sentence may come
        # before the first.
        for before, after in (("conditions required\n", "conditions required\n### Notes\n"),
                              ("conditions required\n", "conditions required\n```\nsample\n```\n"),
                              ("conditions required\n", "conditions required\n<!-- by the owner -->\n"),
                              # A box in a code example is an example, in any form.
                              ("conditions required\n", "conditions required\n\n```\n* [x] rejected\n```\n"),
                              ("## Human approval\n", "## Human approval\nDecided by the service owner.\n")):
            with self.subTest(after=after):
                self.assertTrue(self.completed(PROMOTION_FILLED.replace(before, after, 1))["ok"])

    def test_a_decision_or_row_label_is_the_templates_word_for_word(self) -> None:
        """A decision item, ticked or not, and a table row the template labels keep the template's label exactly as it
        writes it, letter case and spaces aside, so no word or mark beside a label changes what it says."""
        tool = load_tool()
        problem = f"Human approval: {tool.DECISION_LABEL}"
        for written in ("- [x] approved?", "- [x] approved!", "- [x] approved.", "- [x] approved /", "- [x] approved (?)"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertEqual(result["not_plain"], [problem], result)
        for written in ("- [x] approved (actually rejected)", "- [x] approved (NOT approved / rejected)",
                        "- [x] approved, but only in part", "- [x] not approved"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertEqual((result["not_exactly_one_ticked"], result["not_plain"]), (["Human approval"], [problem]))
        result = self.completed(PROMOTION_FILLED.replace("- [ ] rejected", "- [ ] rejected outright"))
        self.assertEqual(result["not_plain"], [problem], result)
        for written in ("- [x] Approved", "- [X] approved", "- [x]  approved"):
            with self.subTest(written=written):
                self.assertTrue(self.completed(PROMOTION_FILLED.replace("- [x] approved", written))["ok"])
        # A labeled row is the template's only when its label, as shown, is the template's.
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        for label, missing in (("Risk (actually Low)", True), ("Risk level", True), ("Not Risk", True), ("risk", False),
                               ("**Risk**", True), ("Risk?", True), ("R`is`k", True), ("RISK", False),
                               (f"RIS{chr(0x212A)}", True)):
            with self.subTest(label=label):
                result = self.completed(filled.replace("| Risk | High |", f"| {label} | High |"), "TASK_CONTRACT.md")
                self.assertEqual("Risk (row missing)" in result["not_a_listed_choice"], missing, result)

    def test_a_section_and_a_table_are_named_in_the_templates_words(self) -> None:
        """A heading or label names a section, and a table header and a labeled row are the template's, only when
        written exactly as the template writes it, in plain words, letter case and spacing aside, so no word, mark, or
        code in or beside a name decides what is read under it; --complete refuses a name that may be read as the
        template's and is not it."""
        tool = load_tool()
        # A section heading or label with other words, or with a mark in it, names no section: the section is missing,
        # and the name refused.
        for text, line, missing in (
                (PROMOTION_FILLED.replace("## Human approval", "## Human approval (rejected)"), 39, ["Human approval"]),
                (PROMOTION_FILLED.replace("## Human approval", "## Human approval (example only)"), 39, ["Human approval"]),
                (PROMOTION_FILLED.replace("## Human approval", f"## Human approval {chr(0x627)}"), 39, ["Human approval"]),
                (PROMOTION_FILLED.replace("## Human approval", "## **Human approval**"), 39, ["Human approval"]),
                (COMPLETION.replace("## Status\n", "## Status (actually Blocked)\n"), 3, ["Status"]),
                (COMPLETION.replace("## Status\nComplete", "Status (old): Complete"), 3, ["Status"])):
            with self.subTest(line=text.split("\n")[line - 1]):
                result = self.completed(text, "PROMOTION_REVIEW.md" if "Human approval" in text else None)
                self.assertFalse(result["ok"], result)
                self.assertEqual(result["missing"], missing, result)
                self.assertIn(f"line {line}: {tool.NAME_PROBLEM}", result["not_plain"])
        # A name with marks, a link, or code inside a word, or with a mark after it, names no section, so a second
        # heading written that way is refused, not read as text of the section above it.
        for heading in ("## St**at**us", "## St~~at~~us", "## St[at](memo)us", "## St`at`us", "## Stat*us*",
                        f"## Statu{chr(0x17F)}", "## Status?", "## Status (?!?)", "## Status###", "## Status#",
                        "Status (): Blocked", f"## {''.join(chr(0xFF00 + ord(char) - 0x20) for char in 'Status')}"):
            with self.subTest(heading=heading):
                result = self.completed(COMPLETION + f"\n{heading}\n\nBlocked\n")
                self.assertFalse(result["ok"], result)
                self.assertEqual(result["missing"], [], result)
                self.assertTrue(any(tool.NAME_PROBLEM in problem for problem in result["not_plain"]), result)
        for heading in ("## H**uman** approval", "## H`um`an approval", "## Human approval?", "## Human approval#",
                        "## Human approval###", "## Human approval (?!?)"):
            with self.subTest(heading=heading):
                result = self.completed(PROMOTION_FILLED.replace("## Human approval", heading))
                self.assertEqual(result["missing"], ["Human approval"], result)
                self.assertIn(f"line 39: {tool.NAME_PROBLEM}", result["not_plain"])
        # The template's name, in any letter case, with closing #s after a space, names the section.
        self.assertTrue(self.completed(PROMOTION_FILLED.replace("## Human approval", "## HUMAN APPROVAL"))["ok"])
        self.assertTrue(self.completed(PROMOTION_FILLED.replace("## Human approval", "## Human approval ##"))["ok"])
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        self.assertEqual(self.completed(filled, "TASK_CONTRACT.md")["not_plain"], [])
        # A row label in other words, in another alphabet, in full-width letters, or with code or a mark in it.
        low = "".join(chr(code) for code in (0x043D, 0x0438, 0x0437, 0x043A, 0x0438, 0x0439))
        wide = "".join(chr(0xFF00 + ord(char) - 0x20) for char in "Low")
        for label in (f"Risk ({chr(0x4F4E)})", f"Risk {low}", f"Risk {wide}", "Risk `not Risk`", "**Risk**", "R*is*k",
                      "Risk (actually Low)"):
            with self.subTest(label=label):
                result = self.completed(filled.replace("| Risk | High |", f"| {label} | High |"), "TASK_CONTRACT.md")
                self.assertIn(f"Risk: {tool.LABEL_PROBLEM}", result["not_plain"], result)
        # A header written with marks or code in it, or in other words, is not the template's, so its table is not read for
        # choices, and is refused, since the template's table is then not there.
        two = filled.replace("| Risk | High |", "| Risk | Low / High |")
        for header in ("| Fie**ld** | Value |", "| Field | Val[ue](memo) |", "| Field (old) | Value |", "| **Field** | Value |",
                       "| Field | Val`ue` |", "| Fie`ld` | Value |", "| Field? | Value |", "| Field | Value! |",
                       "| Fie**ld** (old) | Value |", "| Field | Value old |", "| Item | Setting |", "| Value | Value |",
                       "| Value | Field |", "| Field | Value (old [1) x] |", "| Field | (old Value |", "| Field | old) Value |",
                       f"| Field | {''.join(chr(0xFF00 + ord(char) - 0x20) for char in 'Value')} |"):
            with self.subTest(header=header):
                result = self.completed(two.replace("| Field | Value |", header), "TASK_CONTRACT.md")
                self.assertEqual(result["not_plain"], [f"Lane: {tool.TABLE_PROBLEM}", f"Risk: {tool.TABLE_PROBLEM}"], result)
                self.assertNotIn("Risk", result["not_a_listed_choice"], result)
        # A table in a section is held to its header the same way.
        criteria = ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "templates" / "ACCEPTANCE_CRITERIA_TEMPLATE.md"
        template = criteria.read_text(encoding="utf-8").replace("| S-001 | | | Yes / No |", "| S-001 | a | b | Yes |")
        for header, refused in (("| ID | Criterion | Validation | Required |", False),
                                ("| ID | Criterion | Validation | **Required** |", True)):
            with self.subTest(header=header):
                text = template.replace("| ID | Criterion | Validation | Required |", header, 1)
                result = tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)
                self.assertEqual(f"Structural: Required: {tool.TABLE_PROBLEM}" in result["not_plain"], refused, result)
        # In a section, text such as n/a may stand in for the table, but not another table; one beside it is content.
        table = template[template.index("| ID | Criterion | Validation | Required |"):].split("\n\n", 1)[0]
        for written, refused in (("n/a", False), ("| ID | Criterion |\n|---|---|\n| S-1 | a |", True),
                                 (f"{table}\n\n| Date | Note |\n|---|---|\n| May | b |", False)):
            with self.subTest(written=written):
                result = tool.check(self.write("criteria.md", template.replace(table, written, 1)), criteria, TEMPLATES,
                                    complete=True)
                self.assertEqual(f"Structural: Required: {tool.TABLE_PROBLEM}" in result["not_plain"], refused, result)
        # A header that holds the template's cells among others is refused too, so a column added beside them does not
        # keep its table unread.
        for header, delimiter in (("| Field | Value | Note |", "|---|---|---|"), ("| Note | Field | Value |", "|---|---|---|")):
            with self.subTest(header=header):
                widened = "\n".join((line[:-1] + " x |" if line.startswith("| ") and line not in ("| Field | Value |",)
                                      else line) for line in two.split("\n"))
                widened = widened.replace("| Field | Value |\n|---|---|", f"{header}\n{delimiter}", 1)
                result = self.completed(widened, "TASK_CONTRACT.md")
                self.assertIn(f"Risk: {tool.TABLE_PROBLEM}", result["not_plain"], result)
        # A row whose label is not the template's is not the template's row, so R*is*k is refused, and the Risk row is
        # missing.
        result = self.completed(filled.replace("| Risk | High |", "| R*is*k | High / L`o`w |"), "TASK_CONTRACT.md")
        self.assertIn(f"Risk: {tool.LABEL_PROBLEM}", result["not_plain"], result)
        self.assertIn("Risk (row missing)", result["not_a_listed_choice"], result)
        # A second row written with code in its label is refused, beside the template's row as well.
        for label in ("R`is`k", "Ris`k`", "Risk!", "Risk (old [1) x]", "R`is`k (old [1) x]", "(old Risk", "Risk - low",
                      "Risk: now"):
            with self.subTest(label=label):
                result = self.completed(filled.replace("| Risk | High |", f"| Risk | High |\n| {label} | Low |"),
                                        "TASK_CONTRACT.md")
                self.assertIn(f"Risk: {tool.LABEL_PROBLEM}", result["not_plain"], result)
        # The audit report's fixed form is held to its header and its rows the same way.
        audit = ROOT / "02-reliable-ai-workspace-toolkit" / "templates" / "AUDIT_REPORT_TEMPLATE.md"
        report = audit.read_text(encoding="utf-8").replace("Green / Yellow / Red", "Green")
        routing = next(line for line in report.splitlines() if line.startswith("| Routing |"))
        for where, written, what in (
                ("header", report.replace("| Category | Status | Key observation |",
                                          "| Category | Stat`us` | Key observation |"), tool.TABLE_PROBLEM),
                ("row", report.replace(routing, routing + "\n" + routing.replace("| Routing |", "| Rout`ing` |")
                                       .replace("Green", "Red")), tool.LABEL_PROBLEM)):
            with self.subTest(where=where):
                result = tool.check(self.write("audit.md", written), audit, TEMPLATES, complete=True)
                self.assertFalse(result["ok"], result)
                self.assertTrue(any(what in problem for problem in result["not_plain"]), result)
        result = tool.check(self.write("audit.md", report), audit, TEMPLATES, complete=True)
        self.assertFalse(any(tool.LABEL_PROBLEM in problem for problem in result["not_plain"]), result)
        # A named row of a fixed form written with marks in its label is not that row, so the row is missing.
        result = tool.check(self.write("audit.md", report.replace("| Routing |", "| **Routing** |")), audit, TEMPLATES,
                            complete=True)
        self.assertIn("4. Health scorecard: Routing (row missing)", result["not_a_listed_choice"], result)

    def test_a_space_other_than_a_space_or_a_tab_is_refused_on_every_line(self) -> None:
        """A no-break or other space, which Markdown reads as text and not as a blank line, so it joins the lines around
        it, and a control character, are refused on every line, in code and around a wrapper as well; a tab is not."""
        tool = load_tool()
        for space in (chr(0xA0), chr(0x2003), chr(0x3000), chr(0x202F), chr(0x1680), chr(0x85)):
            for text in (COMPLETION.replace("## Status\nComplete", f"## Status\nComplete\n{space}\n/ Blocked"),
                         PROMOTION_FILLED.replace("- [x] approved", f"- [x] approved\n{space}\n/ rejected"),
                         f"{space}\n```markdown\n{COMPLETION}```\n", f"```markdown\n{COMPLETION}```\n{space}\n",
                         COMPLETION.replace("Revert the commit.", f"Revert:\n```\ngit revert{space}HEAD\n```"),
                         COMPLETION.replace("Revert the commit.", f"Revert:\n```\ngit revert HEAD\n```{space}")):
                with self.subTest(space=f"U+{ord(space):04X}", text=text[:0]):
                    line = next(n for n, words in enumerate(text.split("\n"), 1) if space in words)
                    result = self.completed(text, "PROMOTION_REVIEW.md" if "Human approval" in text else None)
                    self.assertIn(f"line {line}: {tool.SPACING_PROBLEM}", result["not_plain"])
        for control in (chr(7), chr(0x1B), chr(0x7F), chr(0x9F)):
            with self.subTest(control=f"U+{ord(control):04X}"):
                result = self.completed(COMPLETION.replace("Revert the commit.", f"Revert:\n```\nx{control}\n```"))
                self.assertIn(f"line 57: {tool.SPACING_PROBLEM}", result["not_plain"])
        for rollback in ("Revert\tthe commit.", "Revert:\n```\n\tgit revert HEAD\n```"):
            with self.subTest(rollback=rollback):
                self.assertTrue(self.completed(COMPLETION.replace("Revert the commit.", rollback))["ok"])

    def test_a_table_is_read_only_where_github_shows_one(self) -> None:
        """A table's second row is a delimiter row with a cell for each cell of the header, no row has more cells than
        the header, and a | in a cell follows one backslash, not two; --complete refuses anything else."""
        tool = load_tool()
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        for old, new, line, what in (("|---|---|", "|---|---|---|", 4, tool.SEPARATOR_PROBLEM),
                                     ("|---|---|", "|---|", 4, tool.SEPARATOR_PROBLEM),
                                     ("|---|---|", "| | |", 4, tool.SEPARATOR_PROBLEM),
                                     ("|---|---|", "| a | b |", 4, tool.SEPARATOR_PROBLEM),
                                     ("|---|---|", f"| {chr(0xA0)}--- | --- |", 4, tool.SEPARATOR_PROBLEM),
                                     ("|---|---|", "|-- -|---|", 4, tool.SEPARATOR_PROBLEM),
                                     ("| Risk | High |", "| Risk | High | Low |", 8, tool.WIDE_ROW),
                                     ("| Risk | High |", "| Risk | High \\\\| Low |", 8, tool.PIPE_PROBLEM)):
            with self.subTest(new=new):
                result = self.completed(filled.replace(old, new, 1), "TASK_CONTRACT.md")
                self.assertIn(f"line {line}: {what}", result["not_plain"])
        for old, new in (("|---|---|", "|:---|---:|"), ("|---|---|", "| :-: | - |"), ("|---|---|", "|\t---\t|---|"),
                         ("| Owner | Ops lead |", "| Owner |"), ("| Owner | Ops lead |", "| Owner | Ops \\| lead |")):
            with self.subTest(new=new):
                result = self.completed(filled.replace(old, new, 1), "TASK_CONTRACT.md")
                self.assertFalse([item for item in result["not_plain"] if item.startswith("line ")], result)
        # A line that starts with | but is in no table is shown as text, so it may not give a name or an answer.
        above = PROMOTION_FILLED.count("\n") + 1
        for written, lines in (("| Human approval |", [1]), ("| **Human approval** |", [1]), ("| Human approval", [1]),
                               ("| Human approval |\n## Notes", [1]), ("| Human approval |\n```\na\n```", [1]),
                               ("| a |\n\n| b |", [1, 3]), ("| a |\n|---|\n| b |\n\n| Human approval |", [5]),
                               ("| Human approval\n| a |\n|---|", [1]), ("| a |\n|---|\n| Human approval", [3]),
                               ("  | Human approval | a |", [1]), ("|---|", [1])):
            for after in ("", "\n- [x] rejected\n"):
                with self.subTest(written=written, after=after):
                    result = self.completed(f"{PROMOTION_FILLED}\n{written}\n{after}")
                    self.assertFalse(result["ok"], result)
                    self.assertEqual([item for item in result["not_plain"] if item.endswith(tool.LONE_ROW)],
                                     [f"line {above + line}: {tool.LONE_ROW}" for line in lines])
        # The last line, with no line end after it.
        result = self.completed(f"{PROMOTION_FILLED}\n| Human approval |")
        self.assertEqual(result["not_plain"], [f"line {above + 1}: {tool.LONE_ROW}"], result)
        for written in ("| Example | State |\n|---|---|\n| Human approval | Done |", "| a |\n|---|", "```\n| Human approval |\n```",
                        "| a |\n|---|\n\nText.\n\n| b |\n|---|\n| c |", "Use a | b."):
            with self.subTest(written=written):
                result = self.completed(f"{PROMOTION_FILLED}\n{written}\n")
                self.assertTrue(result["ok"], result)
        # Under a second row that is not a delimiter row there is no table, so no row of it is read for a choice.
        for lines, found in ((["| a | b |", "|---|---|", "| c | d |"], [(["a", "b"], [["c", "d"]])]),
                             (["| a | b |", "|\t:-: | --- |", "| c | d |"], [(["a", "b"], [["c", "d"]])]),
                             (["| a | b |", "|---|", "| c | d |"], []), (["| a | b |", "|---|---|---|", "| c | d |"], []),
                             (["| a | b |", "| c | d |", "|---|---|"], []), ([f"| a | b |", f"|---|{chr(0xA0)}---|"], [])):
            with self.subTest(lines=lines):
                self.assertEqual(tool.tables(lines), found)

    def test_any_box_is_written_as_github_shows_one(self) -> None:
        """Outside a decision, too, a box is written - [ ] label or - [x] label, so an unticked item GitHub shows as a
        box is never left out of what is counted."""
        tool = load_tool()
        criteria = ROOT / "01-agent-readiness-knowledge-elicitation-toolkit" / "templates" / "COMPLETION_CRITERIA_TEMPLATE.md"
        filled = (criteria.read_text(encoding="utf-8")
                  .replace("## Workflow\n-\n", "## Workflow\n- Monthly report\n")
                  .replace("## Required output\n-\n", "## Required output\n- One summary file\n")
                  .replace("- [ ] Output exists.", "- [x] Output exists.")
                  .replace("- [ ] Claims are supported.", "- [x] Claims are supported.")
                  .replace("- [ ] Tests pass.", "- [x] Tests pass.")
                  .replace("- [ ] Required status changed.", "- [x] Required status changed.")
                  .replace("## Rejection conditions\n-\n", "## Rejection conditions\n- Missing rows\n")
                  .replace("The completion report must include:\n\n-\n", "The completion report must include:\n\n- The file name\n"))
        self.assertTrue(tool.check(self.write("criteria.md", filled), criteria, TEMPLATES, complete=True)["ok"])
        for written in ("1. [ ] Required fields exist.", "* [ ] Required fields exist.", "+ [x] Required fields exist.",
                        "- [ ]Required fields exist.", "    - [ ] Required fields exist.", "Done: [x] Required fields exist.",
                        "- [ ] Required fields exist. [x] Output exists."):
            with self.subTest(written=written):
                text = filled.replace("- [ ] Required fields exist.", written)
                result = tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)
                self.assertIn(f"Structural checks: {tool.BOX_PROBLEM}", result["not_plain"])
        # A box item's label is all on its line, so a checklist with nothing ticked cannot pass as text.
        unticked = filled.replace("- [x] Output exists.", "- [ ] Sample output exists.")
        self.assertEqual(tool.check(self.write("criteria.md", unticked), criteria, TEMPLATES,
                                    complete=True)["nothing_ticked"], ["Structural checks"])
        for written in ("- [ ] Sample output\n  exists.", "- [x] Sample output\n  exists.", "- [ ] Sample output\nexists.",
                        "- [ ] Sample output\n> exists.",
                        # A number other than 1, or a mark with nothing after it, starts no item under a line of text.
                        "- [ ] Sample output exists.\n2. still unchecked", "- [ ] Sample output exists.\n0) still unchecked",
                        "- [ ] Sample output exists.\n*\n\nstill unchecked."):
            with self.subTest(written=written):
                text = filled.replace("- [x] Output exists.", written)
                result = tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)
                self.assertFalse(result["ok"], result)
                self.assertIn(f"Structural checks: {tool.WRAPPED_ITEM}", result["not_plain"])
        # Another item, a heading, a blank line, or the next section may follow one.
        text = filled.replace("- [x] Output exists.", "- [x] Output exists.\n- A note on the output.")
        self.assertTrue(tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)["ok"])
        # In a section with boxes, a line indented outside code, which GitHub may show inside the item above it, and a
        # rule are refused, so a checklist with nothing ticked cannot pass as text, and a decision cannot hold another.
        for written in ("- [ ] Sample output exists.\n\n  still unchecked.", "- [ ] Sample output exists.\n  - still unchecked",
                        "- [ ] Sample output exists.\n- - -", "- [ ] Sample output exists.\n* * *",
                        "- [ ] Sample output exists.\n\n---", "- [ ] Sample output exists.\n\n\tstill unchecked.",
                        "- [ ] Sample output exists.\n\n   > still unchecked.", "- [ ] Sample output exists.\n\n___"):
            with self.subTest(written=written):
                result = tool.check(self.write("criteria.md", filled.replace("- [x] Output exists.", written)), criteria,
                                    TEMPLATES, complete=True)
                self.assertFalse(result["ok"], result)
                self.assertIn(f"Structural checks: {tool.ITEM_PART}", result["not_plain"])
        for written in ("- [x] approved\n\n  / rejected", "- [x] approved\n\n  - / rejected",
                        "- [x] approved\n\n  > actually rejected", "- [x] approved\n\n***"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertFalse(result["ok"], result)
                self.assertIn(f"Human approval: {tool.ITEM_PART}", result["not_plain"])
        # A box item after a space may be inside the item above it, another box or not, so what it answers is not certain.
        for written in ("- [x] Output exists.\n  - [x] Sample output exists.", "- [ ] Output exists.\n - [x] Sample.",
                        "- Outputs:\n  - [x] Output exists.", "- [x] Output exists.\n\n   - [ ] Sample output exists."):
            with self.subTest(written=written):
                text = filled.replace("- [x] Output exists.", written)
                result = tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)
                self.assertEqual(result["not_plain"], [f"Structural checks: {tool.BOX_PROBLEM}",
                                                       f"Structural checks: {tool.ITEM_PART}"], result)
        for written in ("- [ ] rejected\n  - [x] approved", "- [x] approved\n  - [ ] rejected",
                        "- [ ] rejected\n   - [x] approved", "- [x] approved\n\n  - [ ] rejected"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved\n- [ ] rejected", written))
                self.assertEqual(result["not_plain"], [f"Human approval: {tool.TICK_PROBLEM}",
                                                       f"Human approval: {tool.ITEM_PART}"], result)
        # Text at the left margin after a blank line is not in an item.
        text = filled.replace("- [x] Output exists.", "- [x] Output exists.\n\nA note.")
        self.assertTrue(tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)["ok"])
        # A link whose text is x is not a box, and neither is a box in code.
        for text in (filled.replace("- [x] Output exists.", "- [x] Output exists, as [x](memo) shows."),
                     filled.replace("## Workflow\n- Monthly report\n", "## Workflow\n- Monthly report\n\n```\nDone: [x] a\n```\n")):
            with self.subTest(text=text):
                self.assertTrue(tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)["ok"])

    def test_what_github_may_show_otherwise_fails_complete(self) -> None:
        """Anywhere in a packet, outside code, --complete refuses what this tool does not read for certain as GitHub
        shows it, naming its line and how to write it, never its words; draft mode only warns."""
        tool = load_tool()
        for rollback, line, what in (
                ("Revert. <!-- note -->", 55, tool.COMMENT_PROBLEM), ("<!-- note --> Revert.", 55, tool.COMMENT_PROBLEM),
                ("<!-->\nRevert.", 55, tool.COMMENT_PROBLEM), ("<!---> Revert.", 55, tool.COMMENT_PROBLEM),
                ("<!-- a --!> b -->", 55, tool.COMMENT_PROBLEM), ("<!-- a\nb --> Revert.", 56, tool.COMMENT_PROBLEM),
                ("<!-- a\nb --!> Revert.\n-->", 56, tool.COMMENT_PROBLEM),
                ("<!-- a --> <!-- b -->", 55, tool.COMMENT_PROBLEM), ("Revert <b>now</b>.", 55, tool.HTML_PROBLEM),
                ("See <https://example.com>.", 55, tool.HTML_PROBLEM), ("Revert <?x?>.", 55, tool.HTML_PROBLEM),
                ("Revert <!x>.", 55, tool.HTML_PROBLEM), ("See [<b>x</b>](memo).", 55, tool.HTML_PROBLEM),
                ("T&#66;D", 55, tool.REFERENCE_PROBLEM), ("Revert &amp; rerun.", 55, tool.REFERENCE_PROBLEM),
                ("See &#x42;.", 55, tool.REFERENCE_PROBLEM),
                ("See `sample\n***\nTBD `end", 57, tool.LOOSE_TICK), ("See `sample\n2. TBD `end", 55, tool.LOOSE_TICK),
                ("Note `\n---\nTBD` here.", 55, tool.LOOSE_TICK), ("### Note `\nTBD` here.", 56, tool.LOOSE_TICK),
                ("| Col 1 | Col 2 |\n| --- | --- |\n| `a | TBD` |", 57, tool.LOOSE_TICK),
                ("See `sample\nthis <!--` TBD -->", 56, tool.COMMENT_PROBLEM),
                ("See [[sample](memo)](x).", 55, tool.NESTED_LINK), ("See [note [sample](memo)](x).", 55, tool.NESTED_LINK),
                ("See [a](a(b(c))/x) here.", 55, tool.NOT_A_LINK), ("See [sample](a(b(c))`) x and `end.", 55, tool.NOT_A_LINK),
                ("See [a](b", 55, tool.NOT_A_LINK), ("See [x][a].\n\n[a]: memo", 57, tool.DEFINITION_PROBLEM),
                ("See [^1].\n\n[^1]: note", 57, tool.DEFINITION_PROBLEM),
                ("Revert:\n  ```\n  git revert HEAD\n  ```", 56, tool.INDENTED_FENCE),
                ("- Revert:\n   ~~~\n   git revert HEAD\n   ~~~", 56, tool.INDENTED_FENCE),
                ("- ```\n  git revert HEAD\n  ```", 55, tool.CONTAINED_PROBLEM),
                ("1. ~~~\n   git revert HEAD", 55, tool.CONTAINED_PROBLEM),
                ("> ~~~\n> git revert HEAD\n> ~~~", 55, tool.CONTAINED_PROBLEM),
                ("    ```\n    sample", 55, tool.CONTAINED_PROBLEM), ("\t~~~", 55, tool.CONTAINED_PROBLEM),
                ("- | a |", 55, tool.CONTAINED_PROBLEM), ("    | a |", 55, tool.CONTAINED_PROBLEM),
                ("| a |\n| - |\n| b |\nc", 58, tool.AFTER_ROW), ("| a |\n| - |\n| b\n\nc", 57, tool.AFTER_ROW),
                ("a | b\n--- | ---", 56, tool.DELIMITER_PROBLEM), ("| a | b\n| --- | --- |", 56, tool.DELIMITER_PROBLEM),
                # A comment whose last line holds --!>, which GitHub reads as its end.
                ("Revert the commit.\n<!-- a\nb --!> TBD -->", 57, tool.COMMENT_PROBLEM),
                # A < before anything but a space, which may open HTML or a link in < >, an email address included.
                ("See <1`a@b.co> TBD and `end.", 55, tool.HTML_PROBLEM), ("See <+`a@b.co> TBD and `end.", 55, tool.HTML_PROBLEM),
                ("See <`a@b.co> TBD and `end.", 55, tool.HTML_PROBLEM), ("See <_a`b@c.co> TBD and `end.", 55, tool.HTML_PROBLEM),
                ("Revert if x <-1.", 55, tool.HTML_PROBLEM),
                # A link's path with a backslash before anything but a punctuation mark, or a control character.
                ("See [sample](a\\ TBD) here.", 55, tool.NOT_A_LINK), ("See [sample](a\\\tTBD) here.", 55, tool.NOT_A_LINK),
                ("See [sample](a(b\\ c)TBD) here.", 55, tool.NOT_A_LINK),
                (f"See [sample]({chr(0x7F)}TBD) here.", 55, tool.NOT_A_LINK),
                (f"See [sample]({chr(7)}TBD) here.", 55, tool.NOT_A_LINK),
                # A heading written with #s ends at the end of its line, so no link runs out of it.
                ("### Note [a](\nTBD)", 55, tool.NOT_A_LINK), ("### Note [a](x\n'TBD')", 55, tool.NOT_A_LINK),
                ("### Note [a](x\n(TBD))", 55, tool.NOT_A_LINK),
                # An emoji code, and a | after two backslashes in a table row.
                ("Revert :x: now.", 55, tool.EMOJI_PROBLEM), (":+1: Revert.", 55, tool.EMOJI_PROBLEM),
                ("Revert :white_check_mark:", 55, tool.EMOJI_PROBLEM),
                ("| Col 1 | Col 2 |\n| --- | --- |\n| `a \\\\| TBD` | ok |", 57, tool.PIPE_PROBLEM),
                # An emoji code is looked for as shown too, so escaped colons, which show as written, hide none.
                ("Revert \\:x\\: now.", 55, tool.EMOJI_PROBLEM),
                # A line break in a link's path or title, which GitHub reads as part of the link.
                ("See [T](\nmemo)BD now.", 55, tool.LINK_BREAK), ("See T[B](memo\n\"title\")D now.", 55, tool.LINK_BREAK),
                ("See ![x](\ni.png) now.", 55, tool.LINK_BREAK),
                # A path that starts with < and has no >, or holds a backslash before a letter, is no path.
                ("See [a](<TBD)", 55, tool.NOT_A_LINK), ("See [a](<x/TBD)", 55, tool.NOT_A_LINK),
                ("See [a](x\\y) here.", 55, tool.NOT_A_LINK),
                # A web address written bare that holds a backtick or a bracket, which GitHub shows as part of it.
                ("See https://example.invalid/`a TBD and `end.", 55, tool.WEB_PROBLEM),
                ("See HTTP://example.invalid/`a TBD and `end.", 55, tool.WEB_PROBLEM),
                ("See www.example.invalid/`a TBD and `end.", 55, tool.WEB_PROBLEM),
                ("See ftp://example.invalid/`a TBD and `end.", 55, tool.WEB_PROBLEM),
                ("See https://example.invalid/[a](TBD)", 55, tool.WEB_PROBLEM),
                ("See www.example.invalid/[a](TBD)", 55, tool.WEB_PROBLEM),
                ("See https://example.invalid/a]b now.", 55, tool.WEB_PROBLEM),
                ("See https://example.invalid/a[b now.", 55, tool.WEB_PROBLEM),
                # A path in < > holds no backslash before a letter either.
                ("See [a](<x\\y>) here.", 55, tool.NOT_A_LINK)):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertFalse(result["ok"], result)
                self.assertIn(f"line {line}: {what}", result["not_plain"])
        # None of these is refused: code with a | or a < in it, a < or & that starts nothing, an escaped <, a comment
        # alone on its lines, a fence that closes three spaces in, a link with one level of parentheses in its path or
        # its path in < >, brackets that make no link, a linked image, a rule, and a table with a blank line or a
        # heading after it.
        for rollback in ("Revert; `a | b` stays.", "Revert; a < b and 3 > 2.", "Revert R&D's change.",
                         "Revert; \\<b> is shown as written.", "Revert; `<b>` and ``a ` b`` stay.",
                         "<!-- note -->\nRevert.", "<!-- a\nb -->\nRevert.", "<!-- a -- b -->\nRevert.",
                         "Revert:\n```\n<b>&amp;\n  ```", "See [a](b(c)d) here.", "See [sample](<a b>) here.",
                         "See [a [b] c](d) here.", "See [![x](i.png)](d) here.", "Revert.\n***\nDone.",
                         "| a |\n| - |\n| b |\n\nRevert.", "| a |\n| - |\n| b |\n## Notes", "Revert. |",
                         "Revert:\n```\n- ```\n    | a |\n```", "- ```git revert``` reverts it.",
                         "> ```git revert``` reverts it.", "See [sample](a\\)b) here.", "See [sample](a\\(b) here.",
                         "Revert if a <\nb.", "Revert at 10:30:00.", "Revert; `:x:` stays.",
                         "| Col 1 | Col 2 |\n| --- | --- |\n| a \\| b | ok |",
                         # A path in < > may hold a placeholder, which is not shown, and so may a bare web address
                         # with no backtick or bracket in it.
                         "See [a](<TBD>) here.", "See https://example.invalid/run_7?x=1 now.",
                         "See www.example.invalid/a-b.", "See `https://example.invalid/[a](b)` here."):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertTrue(result["ok"], result)
        # A section given twice, as a heading or a label, is refused.
        for text in (COMPLETION + "\n## Rollback\nAgain.\n", COMPLETION + "\nRollback: again.\n"):
            with self.subTest(text=text[-20:]):
                result = self.completed(text)
                self.assertEqual(result["not_plain"], [f"Rollback: {tool.REPEATED_SECTION}"], result)
        # Draft mode warns, by line, and never prints the words.
        path = self.write("draft.md", COMPLETION.replace("Revert the commit.", f"Revert <b>{SENTINEL}</b>."))
        result = run(path)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn(f"WARN  not read for certain as GitHub shows it: line 55: {tool.HTML_PROBLEM}", result.stdout)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_the_text_is_read_line_by_line_with_what_is_not_read_for_certain(self) -> None:
        """The reader keeps a backslash before a letter, as GitHub shows it, closes code only on its own line and in
        its own table cell, and names the line of each thing it does not read for certain; a comment is checked as
        strip_comments reads it, outside code only."""
        tool = load_tool()
        for line, words in (("app\\roved", "app\\roved"), ("a\\\\b", "a\\b"), ("dir\\name", "dir\\name"),
                            ("\\TBD", "\\TBD"), ("a\\*b", "a*b"), ("a \\\nb", "a \nb")):
            with self.subTest(line=line):
                self.assertEqual(tool.inline_text(line), words)
        shown, found = tool.read_lines(["a `b", "c` d", "| `x | y` |", "", "[a [b](c)](d) &#66;", "e <i> f](g"])
        self.assertEqual(shown[2], "| `x | y` |")
        self.assertEqual(set(found), {(0, tool.LOOSE_TICK), (1, tool.LOOSE_TICK), (2, tool.LOOSE_TICK),
                                      (4, tool.NESTED_LINK), (4, tool.REFERENCE_PROBLEM), (5, tool.NOT_A_LINK),
                                      (5, tool.HTML_PROBLEM)})
        for lines, numbers in ((["<!-- a -->", "x"], []), (["x <!-- a -->"], [0]), (["<!-- a", "b --> c"], [1]),
                               (["```", "x <!-- a", "```", "<!-- b -->"], []), (["<!-->"], [0]), (["<!-- a --!>"], [0]),
                               (["<!-- a", "--!>", "-->"], [1]), (["`<!--` <!-- a -->"], [0]), (["<!-- a -->  "], []),
                               (["<!-- a --> b <!-- c", "d -->"], [0])):
            with self.subTest(lines=lines):
                self.assertEqual(sorted({number for number, _ in tool.comment_problems(lines)}), numbers)

    def test_no_mark_hides_a_placeholder(self) -> None:
        """A placeholder is found whatever marks, escapes, zero-width or combining characters, or full-width letters
        are written in it; a word that only holds one, such as TODO_LIST, is not one."""
        fullwidth = "".join(chr(0xFF00 + ord(char) - 0x20) for char in "TBD")
        for rollback in ("See T\\*\\*B\\*\\*D.", "See T_B_D.", "See T\\BD.", f"See T{chr(0x200B)}BD.", f"See {fullwidth}.",
                         f"See T{chr(0x301)}BD.", "See TO_DO.", "See T~B~D.", "See TODO_.", f"See T{chr(0x20DD)}BD.",
                         # A letter and a combining mark after it, which may be shown as one letter, are taken apart.
                         f"See T{chr(0x307)}BD.", f"See TB{chr(0x307)}D.",
                         # A * or ~ that opens or closes nothing is shown, so the placeholder beside it is a word.
                         "See p*TBD now.", "See TBD*next now.", "See p**TBD now.", "See plan~TBC now.",
                         # Quotation marks of any kind mention nothing, around the placeholder alone or with more.
                         'See "TBD" here.', 'Neither "TBD" nor "TODO" is left.', 'The `"` mark in "TBD" is shown.',
                         f"See {chr(0x201C)}TBD{chr(0x201D)} here.", 'See *"TBD"* here.', 'See ("TBD") here.',
                         'See "open quote here\nand "TBD" still outside" now.', 'See "TBD" `example` now.',
                         'See "a TBD b".', '| Col 1 | Col 2 | Col 3 |\n| --- | --- | --- |\n| "note | TBD | end" |',
                         f"| Col 1 | Col 2 |\n| --- | --- |\n| {chr(0x201C)}note | TBD{chr(0x201D)} |",
                         'See "a `"` TBD "b"', 'See "a ![x"](i.png) TBD "b"', 'See "no/TBD" now.',
                         'See "TBD:FIXME" here.', f"See {chr(0x201C)}no/TBD{chr(0x201D)} now.",
                         f'See "Ready{chr(0x2014)}TODO" now.', 'See "T_B_D".',
                         # A mark that may be shown beside the placeholder and marks inside it, at once.
                         "See p*T**B**D now.", "See p~T**B**D now.", "See p~T~~B~~D now.", "See p*T*B*D now.",
                         "See T**B**D*next now.", "See p*T_B_D now.", f"See p*T{chr(0x200B)}BD now.",
                         f"See p*{fullwidth} now.", "See p*T\\BD now.", f"See p*T{chr(0x307)}BD now.",
                         "See https://example.invalid/a*T**B**D now.", "See p\\*T**B**D now.",
                         f"See my{chr(0x200B)}TODO now.", "See p*T\\*B\\*D now.",
                         'See "ok"TBD"ok" now.', 'See a"TBD" now.', 'See "T**B**D" now.', 'See "ok "TBD" ok" now.',
                         # A character not assigned, which may show as nothing.
                         f"See T{chr(0x2065)}BD now.", f"See T{chr(0xFFF0)}BD now.",
                         # A letter that shows as a blank is no letter.
                         f"See T{chr(0x1160)}BD now.", f"See T{chr(0x3164)}BD now.", f"See TBD{chr(0x115F)} now.",
                         f'See "ok{chr(0x200B)}"TBD"{chr(0x200B)}"ok" now.'):
            with self.subTest(rollback=rollback):
                self.assertEqual(self.completed(COMPLETION.replace("Revert the commit.", rollback))["placeholders"],
                                 ["Rollback"])
        for rollback in ("See TODO_LIST.", "See my_TODO.", "See XXX_SIZE.", "See the todo list.", "See TBDX.",
                         "See p*TODO_LIST now.", "See my_TODO*x now.", 'See "`TBD`" here.', "See XXXX now."):
            with self.subTest(rollback=rollback):
                self.assertTrue(self.completed(COMPLETION.replace("Revert the commit.", rollback))["ok"])

    def test_every_heading_github_shows_is_one_this_tool_reads(self) -> None:
        """A heading made by a line of = or - under a line of text, and one that does not start its line, are refused,
        so a second Status under either is not read as text of the section above it."""
        tool = load_tool()
        above = COMPLETION.count("\n") + 1
        for written, line, what in (
                ("Status\n---", 2, tool.UNDERLINE_PROBLEM), ("Status\n===", 2, tool.UNDERLINE_PROBLEM),
                ("Status\n  -", 2, tool.UNDERLINE_PROBLEM), ("Status\n=", 2, tool.UNDERLINE_PROBLEM),
                ("St**at**us\n---", 2, tool.UNDERLINE_PROBLEM), ("Two\nlines\n---\t", 3, tool.UNDERLINE_PROBLEM),
                ("> Status\n> ---", 2, tool.UNDERLINE_PROBLEM), ("- Status\n  ---", 2, tool.UNDERLINE_PROBLEM),
                ("10. Status\n    ---", 2, tool.UNDERLINE_PROBLEM), ("Status\n3. x\n---", 3, tool.UNDERLINE_PROBLEM),
                ("> ## Status", 1, tool.HEADING_PLACE), (">## Status", 1, tool.HEADING_PLACE),
                ("- ## Status", 1, tool.HEADING_PLACE), ("1. ## Status", 1, tool.HEADING_PLACE),
                ("+ > # Status", 1, tool.HEADING_PLACE), ("  ## Notes", 1, tool.HEADING_PLACE),
                ("10. x\n\n    ## Status", 3, tool.HEADING_PLACE), ("\t# Status", 1, tool.HEADING_PLACE)):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n\nBlocked\n")
                self.assertFalse(result["ok"], result)
                self.assertIn(f"line {above + line}: {what}", result["not_plain"])
        # A rule after a blank line, a lone - under a heading, a # that starts no heading, and either in a code block.
        for written in ("Done.\n\n---\n\nMore.", "### Notes\n-\n\nNone.", "- #1 is done.\n- C# is used.", "Done -- all of it.",
                        "Sample:\n```\nStatus\n---\n> ## Status\n```"):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n")
                self.assertTrue(result["ok"], result)

    def test_a_label_is_held_to_the_name_it_gives(self) -> None:
        """A line of text that starts by giving what may be read as a section's name, or that is such a name and nothing
        else, is refused like a heading, unless it is the section's own label, which starts its line and a paragraph of
        its own or of labels; a name in a list item, a quote, a table, or a code block is content."""
        tool = load_tool()
        wide = "".join(chr(0xFF00 + ord(char) - 0x20) for char in "Status")
        fold = "(" + "a note, " * 100 + ")"
        above = COMPLETION.count("\n") + 1
        for written in ("St**at**us: Blocked", "**Status**: Blocked", "**Status:** Blocked", "[Status](memo): Blocked",
                        "St[at](memo)us: Blocked", "St`at`us: Blocked", "`Status`: Blocked", "```Status```: Blocked",
                        f"{wide}: Blocked", f"Statu{chr(0x200B)}s: Blocked", "Status?: Blocked", "Status\\: Blocked",
                        f"Status{chr(0xFF1A)} Blocked", "Status##: Blocked", f"Status ({chr(0x65E7)}): Blocked",
                        "Status (old): Blocked", "Status {old}: Blocked", "Status (was: old): Blocked", "St`at`us (old): Blocked",
                        "Stat~~u~~s: Blocked", "**Status**", "***Status***", "__Status__", "**Status (old)**",
                        "(Status): Blocked", "## Status: Blocked", "### St**at**us (old): Blocked",
                        "## `Status`: Blocked", "# (new) Status: Blocked",
                        # A colon in code, a name alone on its line whatever is around it, and a run-in name.
                        "Status`:` Blocked", "`Status:` Blocked", "**Status`:`** Blocked", "`Status: Blocked` is shown.",
                        "`status`", "Status", "[**Status**](memo)", "[Status](memo)", "~~**Status**~~", "St**atus**",
                        "**Status** Blocked", "*Status* Blocked", f"{chr(0x2705)} **Status** Blocked",
                        "Status - Blocked", f"Status {chr(0x2014)} Blocked",
                        f"Status {chr(0x2192)} Blocked", "Status = Blocked", f"Status{chr(0x2014)}Blocked", "Status | Blocked",
                        f"Status{chr(0x2236)} Blocked", f"Status {chr(0x2705)} Blocked", f"Status {chr(0x2022)} Blocked",
                        "## Status - old", "(Status: Blocked)",
                        # A sign with marks around it, or with a space on one side or on none.
                        "Status=Blocked", "Status= Blocked", "Status **=** Blocked", "Status **-** Blocked", "Status**=**Blocked",
                        "## Status **=** Blocked", "## Status=Blocked", "Status- Blocked", "Status -Blocked", "Status--Blocked",
                        "Status -- Blocked", "Status|Blocked", "Status>Blocked", "Status < Blocked", "Status-", "Status (old)-Blocked",
                        f"Status {chr(0x200B)}-{chr(0x200B)} Blocked", "Status `=` Blocked", "Status\\=Blocked",
                        # Code that starts and ends with a space is shown without one at each end.
                        "St` at `us: Blocked", "## St` at `us",
                        # A name alone on its line with more text under it, and a note with a colon in it.
                        "Status\nBlocked",
                        "Status (as the vendor of the export job wrote it in its own report: a draft): Blocked",
                        # Notes in brackets that do not pair, in other brackets, or after a number.
                        "## Status (old [1) x]", "## (old Status", "Status [a (b] c): Blocked", "Status (old: Blocked",
                        f"## Status {chr(0x3010)}old{chr(0x3011)}", "## 1) Status", "## 1. Status", f"Status {fold}: Blocked"):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n")
                self.assertFalse(result["ok"], result)
                self.assertEqual(result["not_plain"], [f"line {above + 1}: {tool.NAME_PROBLEM}"], result)
        # The section's own label, where GitHub shows it inside a list item or a quote, or perhaps as code.
        for written, line in (("  Status: Blocked", 1), ("    Status: Blocked", 1), ("\tStatus: Blocked", 1),
                              ("- a\nStatus: Blocked", 2), ("> a\nStatus: Blocked", 2), ("- a\n  b\nStatus: Blocked", 3),
                              # Right after a line of text, which GitHub shows it as part of, in a list item or not.
                              ("- a\n\n  b\nStatus: Blocked", 4), ("A note.\nStatus: Blocked", 2),
                              ("A note.\\\nStatus: Blocked", 2), ("=\nStatus: Blocked", 2),
                              ("### Notes\nNone.\nStatus: Blocked", 3),
                              # A mix of marks is no rule, so the text or the list above it goes on.
                              ("- a\n-*-\nStatus: Blocked", 3), ("> a\n_*_\nStatus: Blocked", 3),
                              ("- a\n*-*\nStatus: Blocked", 3), ("- a\n-_-\nStatus: Blocked", 3), ("- a\n**_\nStatus: Blocked", 3),
                              ("- a\n- - *\nStatus: Blocked", 3)):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n")
                self.assertIn(f"line {above + line}: {tool.START_PLACE}", result["not_plain"])
        # A name alone on a later line of its paragraph, with more text under it.
        result = self.completed(f"{COMPLETION}\nA note.\\\nStatus\nBlocked\n")
        self.assertEqual(result["not_plain"], [f"line {above + 2}: {tool.NAME_PROBLEM}"], result)
        review = PROMOTION_FILLED.count("\n") + 1
        for written in ("## Human approval **=** Rejected", "## Human approval=Rejected", "Human approval -- rejected",
                        "**Human approval**:", "H[um](memo)an approval:", "Human\napproval:", "**Human\napproval**"):
            with self.subTest(written=written):
                result = self.completed(f"{PROMOTION_FILLED}\n{written}\n\n- [x] rejected\n")
                self.assertIn(f"line {review + 1}: {tool.NAME_PROBLEM}", result["not_plain"])
        # A name that runs over lines may start on any line of its paragraph.
        for written in ("A note.\\\nHuman\napproval:", "A note.\nHuman\napproval:", "A note.\\\n**Human\napproval**",
                        "A note.\nHuman (or\nother)\napproval"):
            with self.subTest(written=written):
                result = self.completed(f"{PROMOTION_FILLED}\n{written}\n\n- [x] rejected\n")
                self.assertIn(f"line {review + 2}: {tool.NAME_PROBLEM}", result["not_plain"])
        # A tab between a label's words is spacing, as in a heading, so this is the section's label, given twice.
        result = self.completed(PROMOTION_FILLED + "\nHuman\tapproval:\n\n- [x] rejected\n")
        self.assertEqual(result["not_plain"], [f"Human approval: {tool.REPEATED_SECTION}"], result)
        for written in ("- **Status**: as the job reports it.", "> Status: as reported.", "The **status** is shown: once.",
                        "**Note:** none.", "**Done.**", "### Exit status: none", "## The `Status: x` line",
                        "Status (one word: Complete) is on line 4.", "- a\n\nThe end: here.", "Rollback *must* be tested.", "Result-only runs pass.",
                        "`status` is failed when records are skipped.", "The result: a) revert, b) rerun.",
                        "a) revert, b) rerun - both work.", "Steps: 1) revert, 2) check the result.", "Results of the run - all good.", "10:30 the job ran - done.",
                        "Rollback was tested: it takes a minute.", "Exit (old [1) x] codes: none.",
                        # A hyphen between two letters joins a word, marks beside it or not, and a sign after other words
                        # ends no name.
                        "Status-only runs pass.", "Status**-**only runs pass.", "Set x=1, then run.", "The status=ok line is shown.",
                        "Pre- and post-checks pass.", "Exit code = 0.", "-- none",
                        "| Col | Note |\n|---|---|\n| Status: | shown |"):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n")
                self.assertTrue(result["ok"], result)
        # A label may follow another, a heading, a rule, a code block, or a blank line after a list.
        for before in ("### Notes\n", "---\n", "- a\n***\n", "- a\n_ _ _\n", "- a\n- - -\n", "> a\n* * * *\n", "```\nsample\n```\n", "A sample:\n```\nsample\n```\n"):
            with self.subTest(before=before):
                text = COMPLETION.replace("## Rollback\nRevert the commit.", f"{before}Rollback: revert the commit.")
                self.assertTrue(self.completed(text)["ok"])
        text = COMPLETION.replace("## Rollback\nRevert the commit.\n\n## Human review required\nYes, before promotion.",
                                  "- a\n\nRollback: revert the commit.\nHuman review required: yes, before promotion.")
        self.assertTrue(self.completed(text)["ok"])

    def test_a_name_in_small_letters_may_be_the_writers_own_words(self) -> None:
        """The templates write each name with a capital, so one in small letters starts no section in a line that goes on from
        the line above it, or in a setting such as status=200; one in capitals is a setting in code. A name that starts a
        paragraph, that a colon follows, or that is written as the template writes it is still held to the template's
        form."""
        tool = load_tool()
        for written in ("`status=200` was observed on all probes.", "`result=0` confirmed it.", "`status: 200` was returned.",
                        "`status>=400` never happened.", "`status != 200` never happened.", "`status|count` is the header.",
                        "`status -s` showed nothing.", "`rollback --to 1.2` was rehearsed.", "`STATUS=ok` was exported.",
                        '`{"status": "ok"}` was returned.', "`$ status --all` ran.", "`next action=none` was set.",
                        "``status=200`` was observed.", "`` status=200 `` was observed.", "**`status=200`** was observed.",
                        "(`status=200` was observed.)", "_`status=200`_ was observed.",
                        "status=200 was returned.", 'status="ok" was logged.', "status=`ok` was logged.", "status==200 held.",
                        "result>0 in each shard.", "_status=200_ was logged.", "### `status=200` on all probes", "### status=200 on all probes",
                        "The response was:\n\n`status=200`",
                        # A sentence that is wrapped before the name, in a paragraph, a list item, a quote, or a label's text.
                        "The test logged\n`status=200` in the response.", "The test logged\nstatus=ok in the response.",
                        "The check confirms\nresult > 0 before it ends.", "We compared it with the\nresult.", "We noted the exit\nstatus\nof each run.",
                        "We rehearsed the\nrollback - it took a minute.", "Each probe returned\n**status** 200.", "It has a\n(status) code.",
                        "One,\ntwo, and\nresult.", "- We compared it with the\n  result.", "- We compared it with the\nresult.",
                        "1. We compared it with the\n   result.", "> We compared it with the\nresult.",
                        # A colon that does not come right after the name, and one in the same code.
                        "All of them passed\n(status: 200 in each).", "We checked the\nresult (see the log): it passed.",
                        "We rehearsed the\n**rollback** twice: it held.", "The log holds\n\"status\": \"ok\" twice.",
                        "The test logged\n`status: 200` in the response.", "The code was\n200: as planned.",
                        # A word left out before and or or.
                        "Status- and lane-level checks passed.", "Rollback- or forward-fix steps ran.", "Status-200 replies came."):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n")
                self.assertTrue(result["ok"], result)
        above = COMPLETION.count("\n") + 1
        for written, line in (("status - blocked", 1), ("status", 1), ("`status`: blocked", 1), ("`status` = blocked", 1),
                              ("`status:` blocked", 1), ("`status =` blocked", 1), ("status = blocked", 1), ("status= blocked", 1),
                              ("**status** blocked", 1), ("## status - blocked", 1), ("## `status`", 1), ("\\`status=x: blocked", 1),
                              ("`Status=Blocked`", 1), ("`Status: Blocked`", 1), ("STATUS=Blocked", 1), ("STATUS: 200 `a=b`", 0),
                              ("### Status=200 on all", 1), ("Status- android build failed.", 1), ("Status - and blocked", 1),
                              ("A note.\nStatus - Blocked", 2), ("A note.\nStatus=Blocked", 2), ("- a\n  Status - Blocked", 2),
                              # A colon right after the name makes it a label on any line, whatever marks it.
                              ("A note.\n**status:** blocked", 2), ("A note.\n**status**: blocked", 2),
                              ("A note.\n_status:_ blocked", 2), ("A note.\n`status`: blocked", 2),
                              ("- A note.\n  **status:** blocked", 2), ("A note,\nand more.\n**next action:** none", 3),
                              ("A note.\\\nstatus - blocked", 2), ("A note.  \nstatus - blocked", 2), ("A note.\n\nstatus - blocked", 3),
                              ("- a\n\nstatus - blocked", 3), ("### Notes\nstatus - blocked", 2), ("---\nstatus - blocked", 2),
                              ("```\na\n```\nstatus - blocked", 4), ("A note.\n\n---\nstatus - blocked", 4),
                              # A rule or a code block right after a line of text ends its paragraph, and an escaped
                              # backtick opens no code.
                              ("A note.\n***\nstatus - blocked", 3), ("A note.\n```\na\n```\nstatus - blocked", 5),
                              ("\\`status: 200\\` was shown.", 1)):
            with self.subTest(written=written):
                result = self.completed(f"{COMPLETION}\n{written}\n")
                self.assertFalse(result["ok"], result)
                if line:
                    self.assertEqual(result["not_plain"], [f"line {above + line}: {tool.NAME_PROBLEM}"], result)
        # The text of a section's own label may run onto the next line too.
        result = self.completed(COMPLETION.replace("## Rollback\nRevert the commit.", "Rollback: revert it, then compare the\nresult."))
        self.assertTrue(result["ok"], result)
        self.assertIn("start the line with another word", tool.NAME_PROBLEM)
        self.assertIn("start the line with another word", tool.START_PLACE)

    def test_a_sentence_may_be_wrapped_before_any_sections_name(self) -> None:
        """Each paragraph and list item of the repository's own guides, wrapped right before each section name in it, is read
        as one sentence: only a name written with a capital, or with a colon right after it, may be taken for a section's.
        Every template writes its names with a capital, which this reading rests on."""
        tool, fields = load_tool(), {}
        for path in sorted(ROOT.glob("0*/templates/*.md")):
            fields.update(tool.parse_template(path)["fields"])
        for name in fields:
            self.assertTrue(next(filter(str.isalpha, name)).isupper(), name)
        named = re.compile(r"(?<=[a-z,;] )[*_`(]*(?:" + "|".join(re.escape(name.lower()) for name in fields) + r")(?![\w-])[^ ]*")
        # One document holds every sentence, each a paragraph of its own; where says which each line comes from.
        lines, where = ["# Packet", ""], {}
        for path in sorted(ROOT.glob("0*/*.md")):
            fences = tool.Fences()
            for line in path.read_text(encoding="utf-8").splitlines():
                text = tool.MARKERS_RE.sub("", line).strip()
                if fences.read(line) != "text" or tool.ATX_RE.match(line) or tool.ROW_RE.match(line) \
                        or path.name.endswith("_COMPLETE.md"):
                    continue
                for found in named.finditer(text):
                    before, after = text[:found.start()].rstrip(), text[found.start():]
                    if tool.LABEL_RE.match(after):
                        continue
                    # The name starts a line with the rest of the sentence after it, or is all of the last line.
                    for wrapped in ((before, after), (before, found.group(0)), (f"- {before}", f"  {after}")):
                        where[len(lines) + 1] = (path.name, *wrapped)
                        lines += [*wrapped, ""]
        self.assertGreater(len(where), 300)
        refused = {number for number, _ in tool.name_problems(lines, fields)}
        self.assertEqual([where[number] for number in sorted(refused & set(where))], [])

    def test_a_name_with_a_note_is_compared_without_it_whatever_is_in_it(self) -> None:
        """Marks, code, links, full-width letters, and notes, one inside another included, are read away at once, so no
        two of them together make a name pass as another."""
        tool = load_tool()
        wide = "".join(chr(0xFF00 + ord(char) - 0x20) for char in "Status")
        for written in ("St`at`us (draft)", f"{wide} (draft)", "Status (old (v1) test)", "St`at`us [old]", "Status {old}",
                        "St`at`us (old", f"St`at`us{chr(0xFF08)}old{chr(0xFF09)}", f"St`at`us {chr(0x65E7)}", "(new) St`at`us",
                        "Status ([old] (v1))", "STAT`US`", "(Status)",
                        "((v1) new) Status", "[new] Status", "{new} St`at`us", f"Stat{chr(0x3164)}us",
                        # Brackets that do not pair leave no way to say what is a note.
                        "Status (old [1) x]", "St`at`us (old [1) x]", "(old Status", "[1) (x] Status", "[1) Status]", "Status )old(",
                        "1) Status", "1. Status", "(1) Status", "old) Status", "older) Status", f"Status {chr(0x300C)}old{chr(0x300D)}", "Status `old`", "Status - old",
                        "Status: old", "Status **-** old", "Status=old", "Status **=** old", "Status- old", "St` at `us"):
            with self.subTest(written=written):
                self.assertTrue(tool.looks_like(written, "Status"))
        for written in ("Status old", "Exit status", "Statuses (all)", "St`at`us of the job", "", "()", "Exits (old [1) x]", "Statuses (old [1) x]",
                        "The status (all)", "a) Exit status", "1. Exit status", "Exit - status", "Status-old", "Exit=status"):
            with self.subTest(written=written):
                self.assertFalse(tool.looks_like(written, "Status"))
        self.assertTrue(tool.looks_like("Risks & lim`its`", "Risks and limits"))
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        for new in ("| R`is`k (old) | Low |", "| Risk (now (very) low) | Low |", "| Risk **-** old | Low |", "| Risk=Low | Low |",
                    "| R` is `k | Low |", "\n| Field | Value **-** old |\n|---|---|\n| Risk | Low |",
                    # A second table that may be read as the first one again.
                    "\n| Field | Val`ue` (old) |\n|---|---|\n| Risk | Low |",
                    "\n| Value (old [1) x] | Field |\n|---|---|\n| Low | Risk |"):
            with self.subTest(new=new):
                result = self.completed(filled.replace("| Risk | High |", f"| Risk | High |\n{new}"), "TASK_CONTRACT.md")
                self.assertIn(f"Risk: {tool.LABEL_PROBLEM}", result["not_plain"], result)
        for header in ("| Item | Value |", "| Field | Meaning |"):
            with self.subTest(header=header):
                more = f"| Risk | High |\n\n{header}\n|---|---|\n| May | Low |"
                result = self.completed(filled.replace("| Risk | High |", more), "TASK_CONTRACT.md")
                self.assertEqual(result["not_plain"], [], result)
        # A header that keeps the column that takes a choice and one more of the template's is its header, changed.
        rule = {"header": ("Category", "Status", "Key observation"), "column": 1}
        for header, like in ((["Category", "Status"], True), (["Status", "Key observation"], True),
                             (["Status", "Category", "Note"], True), (["Area", "Status", "Notes"], False),
                             (["Category", "Key observation"], False), (["Status"], False)):
            with self.subTest(header=header):
                self.assertEqual(tool.may_be_header(header, rule), like)

    def test_the_first_line_is_a_title_and_gives_no_section(self) -> None:
        """With --template, any first line is read as the title, so one that gives a section's name, which GitHub shows as
        that section, is refused, and so is one that is not a title written with one #."""
        tool = load_tool()
        template = TEMPLATES / "COMPLETION_PACKET.md"
        body = COMPLETION.split("\n", 1)[1]
        for first in ("## Status\n\nBlocked", "Status: Blocked", "St**at**us: Blocked", "**Status**\nBlocked", "# Status (old)",
                      "Rollback:\nnone", "  Status: Blocked", "\n# Status: Blocked", "Status`:` Blocked",
                      "[**Status**](memo)", "Status", f"# Status {chr(0x2014)} export job", "# Status **=** Blocked",
                      "# Status=Blocked"):
            with self.subTest(first=first):
                result = tool.check(self.write("first.md", f"{first}\n{body}"), template, TEMPLATES, complete=True)
                self.assertFalse(result["ok"], result)
                self.assertEqual(result["not_plain"], [f"line {2 if first[0] == chr(10) else 1}: {tool.TITLE_PLACE}"], result)
        for first in ("Export job", "## Completion Packet", " # Completion Packet", "- item", "#", "**Completion Packet**"):
            with self.subTest(first=first):
                result = tool.check(self.write("first.md", f"{first}\n{body}"), template, TEMPLATES, complete=True)
                self.assertFalse(result["ok"], result)
                self.assertIn(f"line 1: {tool.TITLE_FORM}", result["not_plain"])
        # A byte-order mark, which some editors write first, is not shown, so the title after it starts the document.
        for first in ("# Completion Packet", "# Export job: status and rollback", "# The status of the export",
                      "\n# Completion Packet #", "<!-- note -->\n#\tCompletion Packet", f"{chr(0xFEFF)}# Completion Packet"):
            with self.subTest(first=first):
                result = tool.check(self.write("first.md", f"{first}\n{body}"), template, TEMPLATES, complete=True)
                self.assertTrue(result["ok"], result)

    def test_the_lines_above_the_first_section_are_checked_too(self) -> None:
        """The title and the lines above the first section, a table there included, belong to no section, so a placeholder
        and a box there are looked for on their own, and a table that takes a choice must be there, title or not."""
        tool = load_tool()
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        self.assertEqual((self.completed(filled, "TASK_CONTRACT.md")["placeholders"],
                          self.completed(filled, "TASK_CONTRACT.md")["not_plain"]), ([], []))
        # Without the title, the table starts the document, and its choices are read all the same.
        for text, unlisted in ((filled.replace("| Risk | High |", "| Risk | Low / High |"), ["Risk"]),
                               (filled.replace("| Risk | High |\n", ""), ["Risk (row missing)"]), (filled, [])):
            for start in ("", "<!-- note -->\n", "\n"):
                with self.subTest(unlisted=unlisted, start=start):
                    result = self.completed(start + text.replace("# Task Contract\n\n", ""), "TASK_CONTRACT.md")
                    line = 2 if start else 1
                    self.assertEqual((result["not_a_listed_choice"], result["not_plain"]),
                                     (unlisted, [f"line {line}: {tool.TITLE_FORM}"]), result)
        # The table may not be left out, in a code block, or four spaces in: no section is there to say n/a.
        table = filled[filled.index("| Field |"):filled.index("\n\n## Objective")]
        for written in ("", f"```\n{table}\n```", "n/a"):
            with self.subTest(written=written):
                result = self.completed(filled.replace(table, written), "TASK_CONTRACT.md")
                self.assertEqual(result["not_plain"], [f"Lane: {tool.TABLE_PROBLEM}", f"Risk: {tool.TABLE_PROBLEM}"], result)
        # A placeholder in the table, in a line of text, or in the title.
        for owner, left in (("TBD", True), ("TODO", True), ("T**B**D", True), ("`TBD`", True), ("tbd", True),
                            ("To be confirmed", True), ("`TBD`, asked in May", False), ("Sam", False)):
            with self.subTest(owner=owner):
                result = self.completed(filled.replace("| Ops lead |", f"| {owner} |"), "TASK_CONTRACT.md")
                self.assertEqual(result["placeholders"], [tool.TOP] if left else [], result)
        for start, left in (("# Completion Packet\n\nTBD", True), ("# Completion Packet\n\nOwner: TODO", True),
                            ("# Completion Packet\n\n    TBD", True), ("# Completion Packet TBD", True),
                            ("# Completion Packet\n\nNo `TBD` is left.", False), ("# Completion Packet\n\n```\nTBD\n```", False),
                            ("# Completion Packet\n\nFor the export job.", False)):
            with self.subTest(start=start):
                result = self.completed(COMPLETION.replace("# Completion Packet", start, 1))
                self.assertEqual((result["placeholders"], result["ok"]), ([tool.TOP] if left else [], not left), result)
        # A box there is counted in no section, in any form.
        for written, line in (("- [x] rejected", 3), ("- [ ] unchecked", 3), ("* [x] rejected", 3), ("Decided: [x]", 3)):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("# Promotion Review\n", f"# Promotion Review\n\n{written}\n"))
                self.assertEqual(result["not_plain"], [f"line {line}: {tool.TOP_BOX}"], result)
        self.assertTrue(self.completed(PROMOTION_FILLED.replace("# Promotion Review\n", "# Promotion Review\n\nSee [x](memo).\n"
                                                                "<!-- [x] -->\n```\n- [x] a\n```\n"))["ok"])
        # The report names them so.
        path = self.write("top.md", COMPLETION.replace("# Completion Packet\n", "# Completion Packet\n\nOwner: TODO\n"))
        self.assertIn(f"FAIL  placeholder left: {tool.TOP} (", run(path, "--complete").stdout)
        self.assertEqual(run(path).returncode, 0)

    def test_a_section_does_not_start_inside_a_list_item(self) -> None:
        """A heading or label a few spaces in, after a ticked item and a blank line, is part of the item, as GitHub shows
        it, so a decision cannot hold another answer under it."""
        tool = load_tool()
        cut = PROMOTION_FILLED[:PROMOTION_FILLED.index("- [x] approved")]
        for written, what in (("  ## Decision and evidence\n  - [x] rejected", tool.HEADING_PLACE),
                              ("   ## Decision and evidence\n\n   Sample.", tool.HEADING_PLACE),
                              ("  ## Decision and evidence\n\n- [x] rejected", tool.HEADING_PLACE),
                              ("  Decision and evidence: / rejected", tool.START_PLACE),
                              ("  Decision and evidence:\n  / rejected", tool.START_PLACE)):
            with self.subTest(written=written):
                result = self.completed(f"{cut}- [x] approved\n\n{written}\n")
                self.assertFalse(result["ok"], result)
                self.assertIn(f"line 42: {what}", [item.replace("line 41:", "line 42:") for item in result["not_plain"]])
        for written in ("## Decision and evidence\nSample.", "Decision and evidence: Sample."):
            with self.subTest(written=written):
                self.assertTrue(self.completed(f"{cut}- [x] approved\n\n{written}\n")["ok"])

    def test_a_line_that_shows_no_words_is_no_answer(self) -> None:
        """An empty link, an empty heading, item, or quote, an image, or a zero-width character beside a checklist with
        nothing ticked explains nothing, and a section that holds nothing else is empty."""
        tool = load_tool()
        criteria = ROOT / "01-agent-readiness-knowledge-elicitation-toolkit" / "templates" / "COMPLETION_CRITERIA_TEMPLATE.md"
        unticked = criteria.read_text(encoding="utf-8")
        first = "- [ ] Output exists."
        for written, silent in (("[]()", True), ("[](memo)", True), ("[](<memo>)", True), ('[](memo "note")', True),
                                ("#", True), ("##", True), (">", True), ("1.", True), ("> 2.", True), ("*", True),
                                (chr(0x200B), True), (chr(0x2060), True), (chr(0x3164), True), ("...", True),
                                ("![note](memo)", True),
                                ("### Notes", True), ("Sample.", False), ("n/a", False), ("`n/a`", False), ("[none](memo)", False),
                                ("> Not needed here.", False), (chr(0x65E0), False)):
            for text in (f"{written}\n\n{first}", f"{first}\n\n{written}\n"):
                with self.subTest(written=written, first=text.startswith(first)):
                    result = tool.check(self.write("criteria.md", unticked.replace(first, text)), criteria, TEMPLATES, complete=True)
                    self.assertEqual("Structural checks" in result["nothing_ticked"], silent, result)
        # What is not shown, such as a link's path, is no content, and only an image GitHub shows is an image.
        for rollback, empty in (("[](a(b)c)", True), ("1.", True), ("> 2.", True), ("[](memo)", True), ("Revert.", False),
                                ("[](a(b)c) \\![", True), ("[](a(b)c) `![`", True), (f"[](a) {chr(0xE003)}", True),
                                ("```\n...\n```", True),
                                # An item's box is no word, and an image four spaces or a tab in may be code.
                                ("- [x] []()", True), ("- [X] [](memo)", True), ("- [ ] []()", True), ("- [x] ...", True), ("- [x] x", False),
                                ("- [x] done", False), ("    ![](plan.png)", True), ("\t![](plan.png)", True),
                                ("  \t![the plan](plan.png)", True), ("   ![](plan.png)", False),
                                ("(as the runbook says)", False), ("![](plan.png)", False), ("[![](plan.png)](memo)", False),
                                ("![the plan](plan.png)", False), ("`git revert`", False), ("```\ngit revert\n```", False)):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertEqual((result["empty"], result["ok"]), (["Rollback"] if empty else [], not empty), result)

    def test_a_bracket_or_a_backtick_in_a_links_path_or_an_images_text_is_refused(self) -> None:
        """Either in a link's path or title would be counted with those of an image or a link around it, and either in an
        image's text, or a < or a backslash there, may end the image elsewhere, so the text after it could be read as
        part of the image."""
        tool = load_tool()
        for rollback, what in (('See ![a [ok](memo "[") ](memo) TBD](memo) now.', tool.IMAGE_TEXT),
                               ("See ![a [ok](p[) ](a) TBD](m) now.", tool.IMAGE_TEXT),
                               ("See ![a [ok](p[) ] TBD](memo) now.", tool.IMAGE_TEXT),
                               ('See ![a ![ok](memo "[") ] TBD](memo) now.', tool.IMAGE_TEXT),
                               ("See ![a [b](`x) ] [c](`y) TBD](m) now.", tool.IMAGE_TEXT),
                               ('See ![a [b](p "`") ] [c](q "`") TBD](m) now.', tool.IMAGE_TEXT),
                               ("See ![a [b](<`x>) ] [c](<`y>) TBD](m) now.", tool.IMAGE_TEXT),
                               ("See ![a ![b](``x) ] ![c](``y) T**B**D](m) now.", tool.IMAGE_TEXT),
                               ("See ![a [ok](memo) b](memo) now.", tool.IMAGE_TEXT), ("See ![a [b] c](memo) now.", tool.IMAGE_TEXT),
                               ("See ![a `[` b](memo) now.", tool.IMAGE_TEXT), ("See ![a \\] b](memo) now.", tool.IMAGE_TEXT),
                               ("See ![a \\* b](memo) now.", tool.IMAGE_TEXT), ("See ![a <b> c](memo) now.", tool.IMAGE_TEXT),
                               ("See [a](b[c) now.", tool.LINK_BRACKET), ("See [a](b]c) now.", tool.LINK_BRACKET),
                               ("See [a](b 'c]') now.", tool.LINK_BRACKET), ("See ![a](b[c) now.", tool.LINK_BRACKET),
                               ("See [a](b`c) now.", tool.LINK_BRACKET), ('See [a](b "`") now.', tool.LINK_BRACKET),
                               ("See [a](<`b>) now.", tool.LINK_BRACKET), ("See ![a](b`c) now.", tool.LINK_BRACKET),
                               ("See [![x](`i.png)](d) now.", tool.LINK_BRACKET),
                               ("See ![a <b c=\"[\"> ] TBD](m) now.", tool.IMAGE_TEXT),
                               ("See ![a <x://y[z> ] TBD](m) now.", tool.IMAGE_TEXT), ("See ![a ` b](c) now.", tool.IMAGE_TEXT)):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertFalse(result["ok"], result)
                self.assertIn(f"line 55: {what}", result["not_plain"])
        for rollback in ("See [a](b%5Bc) now.", "See [a `[` b](memo) now.", "See [`a`](b) and [`c`](d) now.",
                         "See ![the plan, step 2 & 3](plan.png) now.", "See `[a](b[c)` now."):
            with self.subTest(rollback=rollback):
                self.assertTrue(self.completed(COMPLETION.replace("Revert the commit.", rollback))["ok"])

    def test_code_inside_a_word_hides_no_placeholder(self) -> None:
        """Code that holds part of a placeholder, or that stands against one outside it, is read with the words around
        it; a placeholder all in one code span is a mention, whatever stands against the span."""
        opened, closed = load_tool().CODE_MARKS
        for rollback in ("See T`B`D now.", "See `T`BD now.", "See `TB`D now.", "See T``B``D now.", "See [T](memo)`B`D now.",
                         "See [T](m)`B`[D](n) now.", "See T*`B`*D now.", "See T_`B`_D now.", "See x`y`TBD now.", "See TBD`x` now.",
                         "See `TBD`TBD now.", 'See "`ok`"TBD"`ok`" now.', 'See "`a`"TODO"`b`" now.', 'See "TBD"`ok` now.',
                         'See `ok`"TBD" now.', "`T`BD", f"See {opened}TBD{closed} now.", f"See `a{closed}` TBD now.",
                         # A section whose text is placeholders and nothing else, each in code or quotes.
                         "`TBD` `TODO`", "`TBD`, `TODO`.", '"TBD" "TBC"', "1. `TBD`", "> 2) `TBD`", "- `TBD`\n- `TODO`",
                         # What is not shown beside one, such as a link's path, an image's text, or a code block, is no
                         # other word, and to be determined is a placeholder in any number and with any mark in it.
                         "`TBD` [](a(b)c)", "[`TBD`](a(b)c)", "![the plan](a.png) `TBD`", "`TBD`\n```\ngit revert\n```",
                         f"`T{chr(0x200B)}BD`", "To be determined. To be confirmed.", "To be determined, `TBD`.",
                         "T**o** be determined.", "(to be determined)", "To be\ndetermined",
                         # One line or one table cell that is a placeholder and nothing else.
                         "Revert.\n- `TBD`", "Revert.\n- tbd", "Revert.\n### `TODO`", "Revert.\n> `TBC`",
                         # An item's box is no word beside one.
                         "- [x] `TBD`", "- [x] placeholder", "- [X] placeholder", "- [ ] `TBD`", "- [x] to be determined",
                         "Revert.\n\n- [x] placeholder", "- [x] done\n- [x] `TBD`",
                         # To be determined, all of a paragraph, a list item, or a heading.
                         "- Revert it\n- To be determined", "- To be determined\n- Revert it", "1. Revert it\n2. to be confirmed.",
                         "- [x] Revert it\n- [x] To be confirmed", "Revert it.\n\nTo be determined.", "To be determined.\n\nRevert it.",
                         "Revert it.\n\n### Limits\nTo be determined", "- Revert it\n\n---\nTo be determined",
                         "Revert it.\n\n### To be determined\nMore.", "To be determined\n- Revert it", "To be determined\n\n---\n\nMore.",
                         # A quote or a table starts after its paragraph, and a quote's lines are read the same way.
                         "Revert it.\n\nTo be determined\n> Ask the owner.", "Revert it.\n> To be determined",
                         "Revert it.\n\nTo be determined\n| Step | Owner |\n| --- | --- |\n| 1 | Ops |",
                         "> Revert it.\n>\n> To be determined", "> - Revert it.\n> - To be determined",
                         "> To be determined\n>\n> Ask the owner.", "> > Revert it.\n> >\n> > To be determined",
                         # Code that starts and ends with a space is shown without one at each end.
                         "See T` B `D now.", "See ` T `BD now.", "See T`` B ``D now.", "` TBD `",
                         "| Step | Owner |\n| --- | --- |\n| 1 | `TBD` |", "| Step | Owner |\n| --- | --- |\n| 1 | tbd |",
                         "| Step | Owner |\n| --- | --- |\n| 1 | To be confirmed |"):
            with self.subTest(rollback=rollback):
                self.assertEqual(self.completed(COMPLETION.replace("Revert the commit.", rollback))["placeholders"],
                                 ["Rollback"])
        for rollback in ("See ` TBD ` here.", "See T` B`D now.", "See T`B `D now.", "See T` BDx` now.", "See `xTB `D now.",
                         "- [x] `TBD` was removed", "- [x] done",
                         "See `TBD`.", "See (`TBD`) here.", "See **`TBD`** here.", "No `TODO`s are left.", "See x`TBD` here.",
                         "See T` `BD now.", 'See `"TBD" and TODO` here.', "See \"`TBD`\" here.",
                         "See ``a `TBD` b`` here.", "See `TBD` and `T`B here.",
                         # A task's state, and a sentence that runs over lines.
                         "| Step | State |\n| --- | --- |\n| 1 | todo |", "Revert.\n- Todo", "The date is still\nto be confirmed\nby them.",
                         "Revert it; the date is\nto be determined.", "- Revert it; the date is\n  to be confirmed.\n- Rerun it.",
                         "To be determined\nby the owner: which commit to revert.", "- The date is to be determined.\n- Revert it.",
                         "> The date is\n> to be determined.", "> The date is\nto be determined.", "> To be determined\n> by the owner.",
                         "The date is\nto be determined\n> Ask the owner.", "> > The date is\n> > to be determined.",
                         "| Step | Owner |\n| --- | --- |\n| 1 | `TBD` until May |"):
            with self.subTest(rollback=rollback):
                result = self.completed(COMPLETION.replace("Revert the commit.", rollback))
                self.assertTrue(result["ok"], result)

    def test_a_table_value_that_takes_a_choice_is_plain_words(self) -> None:
        """A table cell read for a choice must be plain words, above the first section and in a section alike."""
        tool = load_tool()
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        for cell, refused in (("High", False), ("High (two callers)", False), ("[High](Low)", True), ("`High`", True),
                              ("**High**", True), ("Hi\\gh", True), (f"Hi{chr(0xA0)}gh", True)):
            with self.subTest(cell=cell):
                result = self.completed(filled.replace("| Risk | High |", f"| Risk | {cell} |"), "TASK_CONTRACT.md")
                self.assertEqual(f"Risk: {tool.CELL_PROBLEM}" in result["not_plain"], refused, result)
        criteria = ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "templates" / "ACCEPTANCE_CRITERIA_TEMPLATE.md"
        template = criteria.read_text(encoding="utf-8")
        for value, refused in (("Yes", False), ("**Yes**", True)):
            with self.subTest(value=value):
                text = template.replace("| S-001 | | | Yes / No |", f"| S-001 | a | b | {value} |")
                result = tool.check(self.write("criteria.md", text), criteria, TEMPLATES, complete=True)
                self.assertEqual(any(item.endswith(f": Required: {tool.CELL_PROBLEM}") for item in result["not_plain"]),
                                 refused, result)

    def test_only_a_line_feed_or_a_carriage_return_ends_a_line(self) -> None:
        """Markdown ends a line only at a line feed, a carriage return, or both, so another separator starts no
        section, and a packet written with carriage returns alone is read line by line."""
        for code in (0x0B, 0x0C, 0x1C, 0x1D, 0x1E, 0x85, 0x2028, 0x2029):
            for written in (f"## Rollback{chr(code)}sample\n", f"Sample{chr(code)}Rollback:\n"):
                with self.subTest(code=f"U+{code:04X}", written=written[:2]):
                    result = self.completed(COMPLETION.replace("## Rollback\n", written, 1))
                    self.assertEqual(result["missing"], ["Rollback"], result)
        for ending in ("\r", "\r\n"):
            with self.subTest(ending=repr(ending)):
                self.assertTrue(self.completed(COMPLETION.replace("\n", ending))["ok"])

    def test_a_section_name_is_spaced_only_with_spaces_and_tabs(self) -> None:
        """A heading or label whose name holds a no-break space names no section; any level of heading names one."""
        nbsp = chr(0xA0)
        for written, missing in ((f"Rollback{nbsp}: Revert the commit.", ["Rollback"]),
                                 (f"## {nbsp}Rollback\nRevert the commit.", ["Rollback"]),
                                 (f"## Rollback{nbsp}\nRevert the commit.", ["Rollback"]),
                                 (f"## Roll{nbsp}back\nRevert the commit.", ["Rollback"]),
                                 ("Rollback\t: Revert the commit.", []), ("Rollback :\tRevert the commit.", []),
                                 ("###### Rollback\nRevert the commit.", []), ("### Rollback ##\nRevert the commit.", []),
                                 ("####### Rollback\nRevert the commit.", ["Rollback"])):
            with self.subTest(written=written):
                text = COMPLETION.replace("## Rollback\nRevert the commit.", written)
                result = json.loads(run(self.write("name.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["missing"], missing, result)
        # Any spacing but a space or a tab, inside a name of several words too, names no section; a tab names one.
        for written, missing in ((f"## Task{chr(0x2003)}ID and lane", ["Task ID and lane"]),
                                 (f"## Task ID and{chr(0x3000)}lane", ["Task ID and lane"]),
                                 (f"## Task ID{chr(0x202F)}and lane", ["Task ID and lane"]),
                                 ("## Task\tID and lane", []), ("## Task ID \t and lane", [])):
            with self.subTest(written=written):
                result = self.completed(COMPLETION.replace("## Task ID and lane", written))
                self.assertEqual(result["missing"], missing, result)
        # A heading with a no-break space above the first section does not end the lines above it, so the table there is
        # still read.
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Sometimes").replace("Low / Medium / High / Critical", "High"))
        text = filled.replace("\n", f"\n\n## {nbsp}Objective\n", 1)
        result = json.loads(run(self.write("contract.md", text), "--template", str(contract), "--json").stdout)
        self.assertEqual(result["not_a_listed_choice"], ["Lane"], result)
        # A label's name may hold a digit, as a template's section name may.
        template = self.write("STEP_TEMPLATE.md", "# Step Record\n\n## Step 2\nWhat was done.\n\n## Owner\nWho did it.\n")
        document = self.write("record.md", "# Step Record\n\nStep 2: the export was rerun.\n\nOwner: ops lead\n")
        result = json.loads(run(document, "--template", str(template), "--complete", "--json").stdout)
        self.assertEqual((result["expected_sections"], result["missing"]), (2, []), result)

    def test_a_heading_in_a_templates_code_block_is_not_a_section(self) -> None:
        """A template's example heading, in a code block, is not a section a document must have."""
        template = self.write("MINI.md", "# Mini Record\n\n## Status\nOpen / Closed\n\n## Notes\nAn example:\n```\n"
                                         "## Not a section\n```\n\n## Owner\n")
        document = self.write("record.md","# Mini Record\n\n## Status\nOpen\n\n## Notes\nNone.\n\n## Owner\nOps lead\n")
        result = json.loads(run(document, "--template", str(template), "--complete", "--json").stdout)
        self.assertEqual(result["missing"], [], result)
        self.assertTrue(result["ok"], result)

    def test_placeholders_fail_complete(self) -> None:
        for name, text in (
            ("tbd", COMPLETION.replace("Revert the commit.", "TBD")),
            ("todo", COMPLETION.replace("Revert the commit.", "TODO: write the rollback steps")),
            ("list", COMPLETION.replace("Revert the commit.", "- Revert the commit.\n- TBD: data cleanup")),
            ("mid-sentence", COMPLETION.replace("Revert the commit.", "The rollback steps will be TBD tomorrow.")),
            ("fixme", COMPLETION.replace("Revert the commit.", "Revert the commit (FIXME: which one?).")),
        ):
            with self.subTest(case=name):
                path = self.write(f"{name}.md", text)
                result = json.loads(run(path, "--complete", "--json").stdout)
                self.assertFalse(result["ok"])
                self.assertEqual(result["placeholders"], ["Rollback"])
                self.assertEqual(run(path).returncode, 0)

    def test_a_placeholder_can_be_mentioned_on_purpose(self) -> None:
        for name, rollback in (
            ("code span", "Revert the commit, then search the notes for `TBD` markers."),
            ("quoted code", 'Revert the commit. No section may say "`TODO`".'),
            ("code block", "Revert the commit:\n```\ngit revert HEAD  # TODO in the script is expected\n```"),
            ("lowercase", "Revert the commit; the todo list is in the ticket."),
            ("n/a and pending", "n/a, pending the vendor's answer"),
        ):
            with self.subTest(case=name):
                text = COMPLETION.replace("Revert the commit.", rollback)
                result = json.loads(run(self.write("ok.md", text), "--complete", "--json").stdout)
                self.assertTrue(result["ok"], result)

    def test_a_choice_field_takes_one_of_its_choices(self) -> None:
        for value, ok in (
            ("Complete", True),
            ("Partially Complete: two of the three exports are fixed.", True),
            ("Blocked (waiting for the vendor)", True),
            ("banana", False),
            ("Done", False),
            ("Complete or Blocked", False),
            ("Complete (or blocked)", False),
            ("Complete, pending review", True),
        ):
            with self.subTest(status=value):
                text = COMPLETION.replace("## Status\nComplete", f"## Status\n{value}")
                result = json.loads(run(self.write("status.md", text), "--complete", "--json").stdout)
                self.assertEqual(result["ok"], ok, result)
                if not ok:
                    self.assertEqual(result["not_a_listed_choice"], ["Status"])
                    self.assertEqual(run(self.write("status.md", text)).returncode, 0)

    def test_a_later_paragraph_that_is_another_choice_is_a_second_answer(self) -> None:
        """Another choice, all of a later paragraph as shown, in bold or not, fails; the same choice again, a longer sentence,
        the end of one, a list item, a quote, a heading, a line that ends in a colon, bold right above a list or a table,
        code, and struck-out text are an explanation."""
        for value, ok in (
            ("Complete\n\nBlocked", False),
            ("Complete\n\nblocked.", False),
            ("Complete\n\nPartially complete", False),
            ("Partially complete\n\nComplete", False),
            ("Complete, as planned.\n\nAll of it ran.\n\nBlocked", False),
            ("Complete\n\n---\nBlocked", False),
            ("Complete\n\n### Notes\nBlocked", False),
            ("Complete\n\n**Blocked**", False),
            ("Complete\n\n_Blocked._", False),
            ("Complete\n\n[Blocked](notes.md)", False),
            ("Complete\n\n**Blocked**\n\nThe DNS change is pending.", False),
            ("Complete\n\nBlocked\n\n- the export job", False),
            ("Complete\n\nBlocked\n> The release owner has not approved the export.", False),
            ("Complete\n\n**Blocked**\n\n> The release owner has not approved the export.", False),
            ("Complete\n\nBlocked\n| Job | Owner |\n|---|---|\n| export | ops |", False),
            ("Complete\n\nComplete", True),
            ("Partially complete: two of three.\n\nPartially complete", True),
            ("Complete\n\nPreviously blocked on DNS; resolved today.", True),
            ("Complete\n\nBlocked pending credentials.", True),
            ("Complete\n\nNo shard was\nblocked.", True),
            ("Partially complete\n\nBlocked:\n\n- the export job", True),
            ("Partially complete\n\n**Blocked**\n\n- the export job", True),
            ("Partially complete\n\n_Blocked_\n1. the export job", True),
            ("Partially complete\n\n**Blocked**\n\n| Job | Owner |\n|---|---|\n| export | ops |", True),
            ("Partially complete\n\n**Blocked:**\n\nThe export job.", True),
            ("Partially complete\n\n**Blocked** on DNS.", True),
            ("Complete\n\n**Complete**", True),
            ("Complete\n\nNo shard was\n**blocked**.", True),
            ("Complete\n\nBlocked\nwas its state until Tuesday.", True),
            ("Complete\n\n> Blocked\n\nwas the state last week.", True),
            ("Complete\n\n`Blocked`", True),
            ("Complete\n\nBlocked `export-job`", True),
            ("Complete\n\n~~Blocked~~", True),
            ("Partially complete\n\n### Blocked\n\n- the export job", True),
            ("Partially complete\n\nWhat is left:\n\n- Blocked\n- Complete", True),
            ("Complete\n\n```\nBlocked\n```", True),
        ):
            with self.subTest(status=value):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{value}"))
                self.assertEqual(result["ok"], ok, result)
                self.assertEqual(result["not_a_listed_choice"], [] if ok else ["Status"])
        # Where one choice starts another, the longer one is taken.
        tool, allowed = load_tool(), ["draft", "draft only"]
        self.assertTrue(tool.listed_choice(["Draft only", "", "Draft only"], allowed))
        self.assertFalse(tool.listed_choice(["Draft only", "", "Draft"], allowed))

    def test_an_explanation_may_follow_a_choice(self) -> None:
        adr = ROOT / "04-ai-assisted-systems-engineering-handbook" / "templates" / "ARCHITECTURE_DECISION_RECORD.md"
        template = adr.read_text(encoding="utf-8")
        first = next(line for line in template.split("## Status", 1)[1].splitlines() if line.strip())
        for value, ok in (("Superseded by ADR-0012", True), ("Accepted, replacing the proposed design", False)):
            with self.subTest(status=value):
                text = template.replace(first, value, 1)
                result = json.loads(run(self.write("adr.md", text), "--template", str(adr), "--json").stdout)
                self.assertEqual("Status" not in result["not_a_listed_choice"], ok, result)

    def test_table_cells_take_one_of_their_choices(self) -> None:
        contract = TEMPLATES / "TASK_CONTRACT.md"
        filled = (contract.read_text(encoding="utf-8")
                  .replace("| Task ID | |", "| Task ID | T-9 |").replace("| Owner | |", "| Owner | Ops lead |")
                  .replace("Explore / Build / Promote", "Build").replace("Low / Medium / High / Critical", "High"))
        cases = (
            (filled, []),
            (filled.replace("| Lane | Build |", "| Lane | Sometimes |"), ["Lane"]),
            (filled.replace("| Risk | High |", "| Risk | High or critical |"), ["Risk"]),
            (filled.replace("| Risk | High |", "| Risk | High (two callers) |"), []),
            (filled.replace("| Risk | High |\n", ""), ["Risk (row missing)"]),
            # A cell is read as shown: code is an example, so it takes no choice, and a link is its text.
            (filled.replace("| Risk | High |", "| Risk | `High` |"), ["Risk"]),
            (filled.replace("| Risk | High |", "| Risk | [High](Low) |"), []),
            # A table four spaces in may be code, so its rows are not read.
            (filled.replace("\n## Objective", "\n    | Field | Value |\n    |---|---|\n    | Risk | Sometimes |\n\n"
                                              "## Objective", 1), []),
        )
        for text, expected in cases:
            with self.subTest(expected=expected, text=text[:0]):
                result = json.loads(run(self.write("contract.md", text), "--template", str(contract), "--json").stdout)
                self.assertEqual(result["not_a_listed_choice"], expected, result)
        # A column whose rows all offer the same choices applies to every row of the document's table.
        criteria = ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "templates" / "ACCEPTANCE_CRITERIA_TEMPLATE.md"
        template = criteria.read_text(encoding="utf-8")
        rows = "| S-001 | a | b | Yes |\n| S-002 | c | d | {} |"
        for value, ok in (("No", True), ("Maybe", False), ("", False)):
            with self.subTest(required=value):
                text = template.replace("| S-001 | | | Yes / No |", rows.format(value))
                result = json.loads(run(self.write("criteria.md", text), "--template", str(criteria), "--json").stdout)
                self.assertEqual(not any(n.endswith(": Required") and n.startswith("Structural")
                                         for n in result["not_a_listed_choice"]), ok, result)
        # A table in a code block is an example: its cells are not read, in a section or above the first one.
        example = "```\n| ID | Criterion | Validation | Required |\n|---|---|---|---|\n| S-009 | e | f | Maybe |\n```\n"
        text = template.replace("| S-001 | | | Yes / No |", rows.format("No") + "\n\n" + example.rstrip("\n"), 1)
        result = json.loads(run(self.write("criteria.md", text), "--template", str(criteria), "--json").stdout)
        self.assertFalse([n for n in result["not_a_listed_choice"] if n.startswith("Structural")], result)
        # So is a table four spaces in, which Markdown may read as code, in a section as above the first one.
        indented = "    | ID | Criterion | Validation | Required |\n    |---|---|---|---|\n    | S-009 | e | f | Maybe |"
        text = template.replace("| S-001 | | | Yes / No |", rows.format("No") + "\n\n" + indented, 1)
        result = json.loads(run(self.write("criteria.md", text), "--template", str(criteria), "--json").stdout)
        self.assertFalse([n for n in result["not_a_listed_choice"] if n.startswith("Structural")], result)
        # Above the first section of a packet wrapped in one code block, the table is read as well.
        wrapped = "````\n" + filled.replace("| Lane | Build |", "| Lane | Sometimes |") + "````\n"
        result = json.loads(run(self.write("wrapped.md", wrapped), "--template", str(contract), "--json").stdout)
        self.assertEqual(result["not_a_listed_choice"], ["Lane"], result)
        example = "```\n| Field | Value |\n|---|---|\n| Risk | Sometimes |\n```\n"
        text = filled.replace("\n## Objective", "\n" + example + "\n## Objective", 1)
        self.assertIn(example, text)
        result = json.loads(run(self.write("contract.md", text), "--template", str(contract), "--json").stdout)
        self.assertEqual(result["not_a_listed_choice"], [], result)

    def test_a_fixed_form_table_keeps_every_named_row(self) -> None:
        """The audit health scorecard names its rows; a completed audit cannot drop one or leave one undecided."""
        audit = ROOT / "02-reliable-ai-workspace-toolkit" / "templates" / "AUDIT_REPORT_TEMPLATE.md"
        filled = audit.read_text(encoding="utf-8").replace("Green / Yellow / Red", "Green")
        scorecard = [line for line in filled.splitlines() if line.endswith("|") and "| Green |" in line]
        self.assertEqual(len(scorecard), 12)
        routing = next(line for line in scorecard if line.startswith("| Routing |"))
        security = next(line for line in scorecard if line.startswith("| Security"))
        cases = [
            (filled, []),
            (filled.replace(routing, routing.replace("| Green |", "| Blue |")), ["4. Health scorecard: Status"]),
            (filled.replace(routing, routing + "\n| Extra | Green | Added by the auditor. |"), []),
            (filled.replace(routing, routing + "\n| Extra | | Added by the auditor. |"), ["4. Health scorecard: Status"]),
            # A named row is the template's only when its label is, word for word.
            (filled.replace(routing, routing.replace("| Routing |", "| Routing (actually Red) |")),
             ["4. Health scorecard: Routing (row missing)"]),
            # Two answers to one question, whether or not they agree.
            (filled.replace(routing, routing + "\n" + routing), ["4. Health scorecard: Routing (row listed 2 times)"]),
            (filled.replace(routing, routing + "\n" + routing.replace("| Green |", "| Red |")),
             ["4. Health scorecard: Routing (row listed 2 times)"]),
            # The order of the named rows is free.
            (filled.replace(routing, "\0").replace(security, routing).replace("\0", security), []),
        ]
        for line in scorecard:
            label = line.split("|")[1].strip()
            cases.append((filled.replace(line + "\n", ""), [f"4. Health scorecard: {label} (row missing)"]))
        for text, expected in cases:
            with self.subTest(expected=expected):
                result = json.loads(run(self.write("audit.md", text), "--template", str(audit), "--complete",
                                        "--json").stdout)
                self.assertEqual([n for n in result["not_a_listed_choice"] if n.startswith("4. Health scorecard")],
                                 expected, result)
        # A template's own row label is read word for word too, words in parentheses and & included.
        for label in ("Routing (main)", "Docs & tests"):
            with self.subTest(label=label):
                own = self.write("own_audit.md", audit.read_text(encoding="utf-8").replace("| Routing |", f"| {label} |"))
                result = json.loads(run(self.write("audit.md", filled.replace("| Routing |", f"| {label} |")),
                                        "--template", str(own), "--complete", "--json").stdout)
                self.assertEqual([n for n in result["not_a_listed_choice"] if n.startswith("4. Health scorecard")], [],
                                 result)
                self.assertEqual([n for n in result["not_plain"] if n.startswith("4. Health scorecard")], [], result)
        # A labeled row, such as Risk in the task contract, is also answered once.
        contract = TEMPLATES / "TASK_CONTRACT.md"
        text = (contract.read_text(encoding="utf-8").replace("Explore / Build / Promote", "Build")
                .replace("Low / Medium / High / Critical", "High"))
        text = text.replace("| Risk | High |", "| Risk | High |\n| Risk | Low |")
        result = json.loads(run(self.write("contract.md", text), "--template", str(contract), "--json").stdout)
        self.assertIn("Risk (row listed 2 times)", result["not_a_listed_choice"], result)
        # A single example row marks a register: the document's own rows replace it.
        criteria = ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "templates" / "ACCEPTANCE_CRITERIA_TEMPLATE.md"
        text = criteria.read_text(encoding="utf-8").replace("| S-001 | | | Yes / No |", "| S-101 | a | b | Yes |")
        result = json.loads(run(self.write("criteria.md", text), "--template", str(criteria), "--json").stdout)
        self.assertFalse([n for n in result["not_a_listed_choice"] if "row missing" in n], result)

    def test_a_missing_template_folder_is_named_without_the_title(self) -> None:
        path = self.write("packet.md", "# Completion Packet OPAQUEXYZ\n\n## Status\nComplete\n")
        missing = Path(self.tmp.name) / "nowhere"
        result = run(path, "--template-dir", str(missing))
        self.assertEqual(result.returncode, 2)
        self.assertIn("the --template-dir folder does not exist", result.stderr)
        self.assertNotIn("OPAQUEXYZ", result.stdout + result.stderr)
        self.assertNotIn("nowhere", result.stdout + result.stderr)
        empty = Path(self.tmp.name) / "empty"
        empty.mkdir()
        result = run(path, "--template-dir", str(empty))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Could not tell which template", result.stderr)
        self.assertNotIn("OPAQUEXYZ", result.stdout + result.stderr)

    def test_secret_in_file_name_is_never_printed(self) -> None:
        path = self.write(f"token={SENTINEL}.md", COMPLETION)
        for args in ((), ("--json",), ("--complete",), ("--complete", "--json"), ("--template", str(path))):
            with self.subTest(args=args):
                result = run(path, *args)
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_secret_in_an_argument_is_never_printed(self) -> None:
        path = self.write("done.md", COMPLETION)
        for args in ((f"--bogus=token={SENTINEL}",), ("--template", str(self.dir / f"token={SENTINEL}.md")),
                     ("--token", SENTINEL), (f"--token={SENTINEL}",), ("--json", "--token", SENTINEL),
                     ("--template", str(self.dir / "x.md"), "--token", SENTINEL), (SENTINEL,)):
            with self.subTest(args=args):
                result = run(path, *args)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)
        # argparse quotes and escapes values in its messages; none of that may show the value.
        for value in (f"a\\{SENTINEL}", f"a\t{SENTINEL}", f"a'\"{SENTINEL}", f"a\x01{SENTINEL}"):
            for args in ((f"--complete={value}",), ("--json", f"--complete={value}"), (f"--tem={value}",)):
                with self.subTest(args=args):
                    result = run(path, *args)
                    self.assertEqual(result.returncode, 2)
                    self.assertNotIn(SENTINEL, result.stdout + result.stderr)
                    self.assertIn("--complete" if "complete" in args[-1] else "--template", result.stderr.splitlines()[-1])
        # An unreadable file is named by its argument, not by the path typed for it.
        for document, args, named in ((path, ("--template", f"missing_{SENTINEL}.md"), "the --template file"),
                                      (self.dir / f"missing_{SENTINEL}.md", (), "the document"),
                                      (path, ("--json", "--template", str(self.dir)), "the --template file")):
            with self.subTest(document=document.name, args=args):
                result = run(document, *args)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)
                self.assertIn(named, result.stderr)

    def test_secret_in_body_fails_and_is_never_printed(self) -> None:
        text = COMPLETION.replace("Revert the commit.", f"Revert. token={SENTINEL}")
        path = self.write("secret.md", text)
        for args in ((), ("--complete",), ("--json",)):
            with self.subTest(args=args):
                result = run(path, *args)
                self.assertEqual(result.returncode, 1)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_an_unknown_title_is_not_repeated_beside_the_known_ones(self) -> None:
        """With templates to choose from, the error lists their titles, never the document's."""
        path = self.write("packet.md", "# Field notes OPAQUEXYZ\n\n## Something\ntext\n")
        for args in ((), ("--json",)):
            with self.subTest(args=args):
                result = run(path, *args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Known titles: ", result.stderr)
                self.assertIn("Completion Packet", result.stderr)
                self.assertNotIn("OPAQUEXYZ", result.stdout + result.stderr)

    def test_secret_in_a_known_template_title_is_never_printed(self) -> None:
        """The known titles come from the template folder, and they are redacted like everything else."""
        folder = Path(self.tmp.name) / "templates"
        folder.mkdir()
        (folder / "NOTES.md").write_text(f"# Notes token={SENTINEL}\n\n## A\nx\n\n## B\ny\n\n## C\nz\n", encoding="utf-8")
        path = self.write("other.md", "# Something else\n\n## A\nx\n")
        for args in ((), ("--json",)):
            with self.subTest(args=args):
                result = run(path, "--template-dir", str(folder), *args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Known titles: Notes [hidden]", result.stderr)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_secret_in_unknown_title_is_never_printed(self) -> None:
        path = self.write("odd.md", f"# token={SENTINEL}\n\n## Something\ntext\n")
        result = run(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Could not tell which template", result.stderr)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
