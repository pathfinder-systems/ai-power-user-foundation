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
        nothing; three spaces in, it does; a placeholder there still fails."""
        approval = "- [x] approved\n- [ ] rejected\n- [ ] conditions required"
        unticked = approval.replace("[x]", "[ ]")
        for written, key in ((f"{unticked}\n\n    - [x] approved", "nothing_ticked"),
                             (f"{unticked}\n\n\t- [x] approved", "nothing_ticked"),
                             ("\n    - [x] approved\n", "not_exactly_one_ticked"),
                             (approval.replace("- [x]", "   - [x]"), None)):
            with self.subTest(written=written):
                text = PROMOTION_FILLED.replace(approval, written)
                result = json.loads(run(self.write("indented.md", text), "--complete", "--json").stdout)
                if key is None:
                    self.assertTrue(result["ok"], result)
                else:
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
        for status, key in (("Complete\n\nAn example: `Complete / Blocked`.", None), ("[Complete](Blocked)", None),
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
        tool = load_tool()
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
        for status, key in (('[Complete](Blocked "notes")', None), ("[Complete](a(Blocked)b)", None),
                            ("Complete [note](a`) / Blocked `", "not_a_listed_choice"),
                            ("![Complete](img.png)", "not_a_listed_choice"),
                            ("[Complete](memo 'Blocked')", None), ("Com**plete**", None),
                            # A link that runs onto the next line gives the first line its words.
                            ("[Complete\nnow](memo)", None)):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertEqual(result[key] if key else result["ok"], ["Status"] if key else True, result)

    def test_a_paragraph_is_read_across_its_lines(self) -> None:
        """A link or code may run from one line of a paragraph to the next, as in Markdown, but not past a blank line
        or into a line that starts a block of its own, such as a list item or a heading."""
        for rollback, key in (("See [sample\ntext](TBD).", None), ("See `example\nTBD` here.", None),
                              ("See `example\n\nTBD` here.", "placeholders"), ("See [sample\n\ntext](TBD).", "placeholders"),
                              ("- See `a\n- TBD` here.", "placeholders"), ("See `a\n> TBD` here.", "placeholders"),
                              ("See [a\nb\nc](TBD).", None), ("Revert.\n\n`sample\nTBD` here.", None),
                              ("T**B**D", "placeholders"), ("See T**B**D here.", "placeholders"), ("See T*B*D.", "placeholders"),
                              ("See T~~B~~D.", "placeholders"), ("See T\\*\\*B\\*\\*D.", None)):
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
        # Every line keeps its place: what follows code or a link that runs over lines is read where it ends.
        for lines, shown in ((["a `b", "c` d", "", "e"], ["a", "d", "", "e"]),
                             (["a [b](c", "'t') d", "Status: x"], ["a b", "d", "Status: x"]),
                             (["a ![b", "c](d) e", "f"], ["a", "e", "f"]), (["a `b", "- c` d"], ["a `b", "- c` d"])):
            with self.subTest(lines=lines):
                self.assertEqual([" ".join(line.split()) for line in tool.shown_lines(lines)], shown)
        result = self.completed(COMPLETION.replace("## Status\nComplete", "## Status\nCom_plete"))
        self.assertEqual(result["not_a_listed_choice"], ["Status"], result)
        # The choice on a section's first line is read with the paragraph, so code that runs onto the next line
        # shows no choice from the first.
        result = self.completed(COMPLETION.replace("## Status\nComplete", "## Status\nComplete `Blocked\nnote` here."))
        self.assertTrue(result["ok"], result)

    def test_what_markdown_shows_is_read_exactly(self) -> None:
        """Escapes, empty and spaced link text, a curly-quoted mention, code beside a word, and an unclosed run of
        backticks are each read as Markdown shows them."""
        lquote, rquote = chr(0x201C), chr(0x201D)
        for rollback, key in (("See \\\\[sample](TBD) here.", None), ("See [a\\]b](TBD) here.", None),
                              ("See [a b](TBD) here.", None), (f"See {lquote}TBD{rquote} here.", None),
                              ('See "TBD" here.', None), ("See T`x`BD here.", None), ("See ``TBD` here.", "placeholders"),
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
        # A line indented as code beside a live choice decides nothing, so the choice stands.
        for status in ("[Complete]()", "Complete\n \tComplete / Blocked", "Complete\n    Complete / Blocked",
                       "Complete\n\n    Complete / Blocked"):
            with self.subTest(status=status):
                result = self.completed(COMPLETION.replace("## Status\nComplete", f"## Status\n{status}"))
                self.assertTrue(result["ok"], result)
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
        four spaces or a tab, [x] or [X], and a space or tab before a label outside code that is not an image."""
        nbsp = chr(0xA0)
        for written in ("-     [x] approved", "- [x]approved", "- [x] `approved`", "- [x] ![approved](sample)",
                        f"{nbsp}- [x] approved", f"-{nbsp}[x] approved", f"- [x]{nbsp}approved", "-[x] approved",
                        "- [x ] approved", "- [*] approved"):
            with self.subTest(written=written):
                result = self.completed(PROMOTION_FILLED.replace("- [x] approved", written))
                self.assertFalse(result["ok"], result)
                self.assertIn("Human approval", result["not_exactly_one_ticked"] + result["nothing_ticked"], result)
        for written in ("- [x] approved", "* [x] approved", "+ [X] approved", "-    [x] approved", "-\t[x] approved",
                        "   - [x] approved", "- [x]\tapproved", "- [x] [approved](memo)", "- [x] **approved**"):
            with self.subTest(written=written):
                self.assertTrue(self.completed(PROMOTION_FILLED.replace("- [x] approved", written))["ok"])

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
            ("quotes", 'Revert the commit. No section may say "TODO".'),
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
