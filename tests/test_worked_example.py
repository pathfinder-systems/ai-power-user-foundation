"""Run the worked example's verify.py, and check that it fails when a link breaks.

Each broken-link test changes one thing in a copy of the example and expects
the matching check to fail, so a check that can never fail is caught here.
Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from datetime import datetime, timezone
from pathlib import Path

try:
    import jsonschema  # noqa: F401
    HAVE_JSONSCHEMA = True
except ImportError:  # pragma: no cover - depends on the environment
    HAVE_JSONSCHEMA = False

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "worked-example"
REVIEW = "4-promotion-review.md"
# Who gives each approval, as the record that decides it writes them: a spec its owner field, the review its sentence.
GIVEN_BY = {"DS-BRIEF-001 v1.1": '"Research lead"', "ES-BRIEF-001 v1.1": '"Research lead"', "PR-BRIEF-001": '"research lead"'}
CUTOFF = datetime(2026, 11, 1, tzinfo=timezone.utc)
# What verify.py says of any character but printable ASCII, the em dash, and the minus sign.
OTHER = "a character these records do not use"
UNREAD = ("holds a key twice, a character these records do not use, or a number JSON does not allow, so verify.py does "
          "not read it; see the markdown check")


def run_verify(folder: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(folder / "verify.py"), "--foundation", str(ROOT), *args],
        capture_output=True, text=True, encoding="utf-8",
    )


def failures(stdout: str, check: str) -> str:
    """The problem lines verify.py prints under one failed check."""
    found = re.search(rf"^FAIL  {check}\n((?:      .*\n)*)", stdout, re.MULTILINE)
    return found.group(1) if found else ""


def load_checker():
    spec = importlib.util.spec_from_file_location("check_items", EXAMPLE / "check_items.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_verify():
    """verify.py as a module, so its readers can be called directly."""
    spec = importlib.util.spec_from_file_location("verify", EXAMPLE / "verify.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReaderTests(unittest.TestCase):
    """verify.py's readers, called directly, for what a whole run cannot tell apart."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.verify = load_verify()

    def test_a_sentence_keeps_the_marks_that_close_it(self) -> None:
        """Each sentence keeps its closing marks and link, and the next starts after the space, so a phrase read from
        a sentence is read whole."""
        split = self.verify.split_sentences
        for words, pieces in (("[Run 2 ended.](memo) Next.", ["[Run 2 ended.](memo)", "Next."]),
                              ("**Run 2 ended.** Next.", ["**Run 2 ended.**", "Next."]),
                              # An escaped * is shown, so it ends nothing; the markdown check refuses it (see CLOSERS).
                              ("Run 2 ended.\\* Next.", ["Run 2 ended.\\* Next."]),
                              ("*Run 2 ended.* Next.", ["*Run 2 ended.*", "Next."]),
                              ("Run 2 *vs*. Run 1.", ["Run 2 *vs*. Run 1."]),
                              ("Run 2 `a. b` ended. Next.", ["Run 2 `a. b` ended.", "Next."]),
                              # A stop in a link's words ends nothing; a link whose path is not plain ends nothing.
                              ("[Run 2 ended. Run 1](memo) next.", ["[Run 2 ended. Run 1](memo) next."]),
                              ("[Run 2 ended.](a b) Run 1.", ["[Run 2 ended.](a b) Run 1."])):
            with self.subTest(words=words):
                self.assertEqual([piece.strip() for piece in split(words)], pieces)
        # A JSON string is split only where a stop is followed by a space, as written.
        self.assertEqual([piece.strip() for piece in split("Run 2.](a b) Run 1. Next.", False)],
                         ["Run 2.](a b) Run 1.", "Next."])

    def test_a_box_reads_as_its_letter_and_code_as_written(self) -> None:
        """A list item's box reads as its letter, or as nothing when empty, while a bracket in code is shown, so it
        is kept."""
        visible = self.verify.visible
        self.assertEqual(visible("[x] Run 2 ended."), "x Run 2 ended.")
        self.assertEqual(visible("[ ] Run 2 ended."), "Run 2 ended.")
        self.assertEqual(visible("Run 2 read `a[1]`."), "Run 2 read a[1].")

    def test_a_link_keeps_the_backslashes_shown_before_it(self) -> None:
        """Two backslashes before a link show one, which is kept, so T\\\\[-](memo)5 reads as T\\-5, not as T-5."""
        visible = self.verify.visible
        self.assertEqual(visible("T\\\\[-](memo)5"), "T\\-5")
        self.assertEqual(visible("a \\\\[b](c) d"), "a \\b d")

    def test_a_json_file_with_a_key_twice_is_refused_by_every_reader(self) -> None:
        """The blocks of a JSON file are read only from a file every check reads, so a key held twice is refused."""
        with self.assertRaises(self.verify.Unsupported):
            self.verify.blocks("sample.json", '{"a": 1, "a": 2}')
        with self.assertRaises(self.verify.Unsupported):
            self.verify.blocks("sample.json", '{"a": NaN}')
        self.assertEqual(list(self.verify.blocks("sample.json", '{"a": "b"}')), ["a", "b"])

    def test_a_key_given_twice_is_named_once_however_often_it_is_reached(self) -> None:
        """A key given three times is one repeated key, and a place reached twice gives its message once."""
        self.assertEqual(self.verify.pairs([("a", 1), ("a", 2), ("a", 3)]).repeated, ["a"])
        found = self.verify.json_problems("x.json", self.verify.decode('{"y": {"z": 1, "z": 2}, "y": {"z": 3, "z": 4}}'))
        self.assertEqual([message.split(" appears")[0] for message in found],
                         ['x.json: (the top level): the key "y"', 'x.json: y: the key "z"'])

    def test_a_json_place_is_named_one_way(self) -> None:
        path = self.verify.json_path
        for where, named in (((), "(the top level)"), (("a", 0, "b"), "a/0/b"), (("",), '""'), (("a/b",), '"a/b"'),
                             (("0",), '"0"'), ((0,), "0"), (("a b",), "a b"), (("a  b",), '"a  b"'),
                             ((" a",), '" a"'), (("a\nb",), '"a[U+000A]b"'), (('a"b',), '"a\\"b"'),
                             (("[0]",), '"\\[0]"'), (("a\\b",), '"a\\\\b"'), (("a.b-c_d",), "a.b-c_d"),
                             (("the top level",), "the top level"), (("(the top level)",), '"(the top level)"'),
                             (("a\tb",), '"a[U+0009]b"')):
            with self.subTest(where=where):
                self.assertEqual(path(where), named)
        # The top level and a key named "the top level" are two places, each with its own message.
        found = self.verify.json_problems("x.json", self.verify.decode('{"a": 1, "a": 2, "the top level": {"a": 3, "a": 4}}'))
        self.assertEqual([message.split(" appears")[0] for message in found],
                         ['x.json: (the top level): the key "a"', 'x.json: the top level: the key "a"'])


class WorkedExampleTests(unittest.TestCase):
    def test_verify_passes(self) -> None:
        result = run_verify(EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("FAIL", result.stdout)
        if HAVE_JSONSCHEMA:
            self.assertNotIn("SKIP", result.stdout)
            self.assertIn("Result: PASS (10 passed, 0 failed)", result.stdout)
        else:
            self.assertIn("Result: PASS (9 passed, 0 failed, 1 skipped)", result.stdout)

    def test_changed_lists_what_a_rule_change_reopens(self) -> None:
        result = run_verify(EXAMPLE, "--changed", "R-2")
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = json.loads((EXAMPLE / "trace.json").read_text(encoding="utf-8"))
        rule = next(r for r in trace["requirements"] if r["id"] == "R-2")
        listed = set(re.findall(r"^    (\S+)", result.stdout, re.MULTILINE))
        self.assertTrue(set(rule["must_appear_in"]) <= listed, result.stdout)
        for expected in (
            "Acceptance criteria: AC-2",
            "Tests to re-run, 3 trials each: T-3",
            "Fixture items to re-check: I-04, I-10, I-11",
            "trace.json (this rule's summary and links)",
            "tests/test_worked_example.py",
            "evidence/trials.json",
            "five trials per task",
        ):
            self.assertIn(expected, result.stdout)
        # A fixed list, not one read from trace.json, so a lost approval cannot shorten what is expected.
        for approval, record in (("DS-BRIEF-001 v1.1", "1-delegation-spec.json"), ("ES-BRIEF-001 v1.1", REVIEW),
                                 ("PR-BRIEF-001", REVIEW)):
            # Each on its own line, so one approval's approver or date cannot stand in for another's.
            self.assertRegex(result.stdout, rf"(?m)^    {re.escape(approval)} \({re.escape(record)}\), "
                                            rf"given by {re.escape(GIVEN_BY[approval])} on 2026-11-17$")
        self.assertEqual(run_verify(EXAMPLE, "--changed", "R-9").returncode, 2)

    def test_wrong_foundation_folder_is_an_input_problem(self) -> None:
        result = subprocess.run(
            [sys.executable, str(EXAMPLE / "verify.py"), "--foundation", str(EXAMPLE)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 2)

    def test_superseded_order_neither_cites_r2_nor_quotes_rules(self) -> None:
        """The README says a trace check would have caught the missing R-2, but not the reworded R-1."""
        order = (EXAMPLE / "4-task-contract-001.json").read_text(encoding="utf-8")
        self.assertRegex(order, r"\(R-1\)")
        self.assertNotRegex(order, r"R-2(?!\d)")
        self.assertNotIn("quoted", order)


class CheckerTests(unittest.TestCase):
    """Cases beyond the fixtures."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.checker = load_checker()

    def record(self, published: str, kind: str = "primary", url: str | None = "https://x.example/") -> dict:
        source = {"kind": kind, "published": published}
        if url is not None:
            source["url"] = url
        return self.checker.decide({"id": "X", "sources": [source]}, CUTOFF)

    def decide(self, published: str, kind: str = "primary") -> str:
        return self.record(published, kind)["decision"]

    def run_checker(self, data: dict) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(EXAMPLE / "check_items.py"), str(path)],
                capture_output=True, text=True, encoding="utf-8",
            )

    def test_offsets_that_are_not_whole_hours(self) -> None:
        """R-1: the publisher's offset is applied, including +05:30 and the basic form +0530."""
        self.assertEqual(self.decide("2026-11-01T05:30:00+05:30"), "exclude")  # exactly the cutoff
        self.assertEqual(self.decide("2026-11-01T05:31:00+05:30"), "include")
        self.assertEqual(self.record("2026-11-01T09:00:00+0900")["rule"], "R-1")
        self.assertEqual(self.decide("2026-11-01T09:00:00+0900"), "exclude")
        self.assertEqual(self.decide("2026-11-01T09:01:00+0900"), "include")

    def test_one_second_after_the_cutoff(self) -> None:
        """R-1: after means after, to the second and below."""
        self.assertEqual(self.decide("2026-11-01T00:00:01Z"), "include")
        record = self.record("2026-11-01T00:00:00.250Z")
        self.assertEqual(record["decision"], "include")
        self.assertEqual(record["utc"], "2026-11-01T00:00:00.25Z")
        self.assertEqual(self.decide("2026-11-01T00:00:00.000001Z"), "include")
        self.assertEqual(self.decide("2026-11-01T00:00:00.000000Z"), "exclude")

    def test_precision_finer_than_a_microsecond_is_refused(self) -> None:
        """R-1: a seventh digit would be rounded away and could cross the cutoff, so it is an input error."""
        with self.assertRaises(self.checker.InputError):
            self.record("2026-11-01T00:00:00.0000001Z")
        item = {"id": "X", "sources": [{"kind": "primary", "url": "https://x.example/", "published": "2026-11-02T00:00:00Z"}]}
        for cutoff in ("2026-11-01T00:00:00.0000001Z",):
            with self.subTest(cutoff=cutoff):
                result = self.run_checker({"cutoff": cutoff, "items": [item]})
                self.assertEqual(result.returncode, 2, result.stdout)
        late = dict(item, sources=[dict(item["sources"][0], published="2026-11-01T00:00:00.0000001Z")])
        self.assertEqual(self.run_checker({"cutoff": "2026-11-01T00:00:00Z", "items": [late]}).returncode, 2)

    def test_only_one_timestamp_form_is_read(self) -> None:
        """Other forms are refused before any conversion, so none can be cut off or guessed."""
        self.assertEqual(self.decide("2026-11-01T00:00:00,000001Z"), "include")
        self.assertEqual(self.decide("2026-11-01T09:01+09:00"), "include")
        refused = ("20261101T000000.1234567Z", "20261101T000001Z", "2026-11-01.123456", "2026-11-01 00:00:01Z",
                   "2026-11-01Z", "2026-11-01T00:00:01.Z", "2026-11-01T24:00:00Z", "2026-11-01T00:00:01+2400",
                   "2026-11-1T00:00:01Z", " 2026-11-01T00:00:01Z", "2026-11-01T00:00:01Z\n")
        item = {"id": "X", "sources": [{"kind": "primary", "url": "https://x.example/", "published": "2026-11-02T00:00:00Z"}]}
        for text in refused:
            with self.subTest(published=text):
                with self.assertRaises(self.checker.InputError):
                    self.record(text)
            with self.subTest(cutoff=text):
                self.assertEqual(self.run_checker({"cutoff": text, "items": [item]}).returncode, 2)

    def test_offsets_are_bounded(self) -> None:
        """An offset runs from -12:00 to +14:00 with minutes 00 to 59; anything else is refused, not converted."""
        self.assertEqual(self.decide("2026-11-01T14:01:00+14:00"), "include")
        self.assertEqual(self.decide("2026-10-31T12:01:00-12:00"), "include")
        self.assertEqual(self.decide("2026-10-31T12:00:00-1200"), "exclude")
        item = {"id": "X", "sources": [{"kind": "primary", "url": "https://x.example/", "published": "2026-11-02T00:00:00Z"}]}
        for text in ("2026-11-01T00:30:00+00:60", "2026-11-01T00:30:00+05:99", "2026-11-01T00:30:00+0560",
                     "2026-11-01T14:01:00+14:01", "2026-11-01T14:01:00+15:00", "2026-10-31T12:01:00-12:30",
                     "2026-10-31T12:01:00-13:00"):
            with self.subTest(published=text):
                with self.assertRaises(self.checker.TimestampError):
                    self.record(text)
            with self.subTest(cutoff=text):
                result = self.run_checker({"cutoff": text, "items": [item]})
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn("an offset runs from -12:00 to +14:00", result.stderr)

    def test_dates_at_the_calendars_limits_are_refused(self) -> None:
        """A UTC moment or range that the calendar cannot hold is an input problem, not a crash."""
        item = {"id": "X", "sources": [{"kind": "primary", "url": "https://x.example/", "published": "2026-11-02T00:00:00Z"}]}
        for text in ("0001-01-01T00:00:00+14:00", "0001-01-01", "0001-01-01T05:00:00", "9999-12-31",
                     "9999-12-31T20:00:00", "9999-12-31T23:59:59-12:00"):
            with self.subTest(published=text):
                with self.assertRaises(self.checker.TimestampError):
                    self.record(text)
                late = dict(item, sources=[dict(item["sources"][0], published=text)])
                result = self.run_checker({"cutoff": "2026-11-01T00:00:00Z", "items": [late]})
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        for cutoff in ("0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-12:00"):
            with self.subTest(cutoff=cutoff):
                result = self.run_checker({"cutoff": cutoff, "items": [item]})
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.decide("0001-01-01T00:00:00Z"), "exclude")
        self.assertEqual(self.decide("9999-12-31T23:59:59Z"), "include")

    def test_a_repeated_item_id_is_refused(self) -> None:
        item = {"id": "X", "sources": [{"kind": "primary", "url": "https://x.example/", "published": "2026-11-02T00:00:00Z"}]}
        result = self.run_checker({"cutoff": "2026-11-01T00:00:00Z", "items": [item, item]})
        self.assertEqual(result.returncode, 2)
        self.assertIn("repeated: X", result.stderr)

    def test_ranges_for_timestamps_without_an_offset(self) -> None:
        """R-2: a timestamp with no offset could be any moment from UTC-12 to UTC+14."""
        self.assertEqual(self.decide("2026-10-30"), "exclude")
        self.assertEqual(self.decide("2026-11-01T12:00:00"), "escalate")
        self.assertEqual(self.decide("2026-11-01T14:01:00"), "include")
        self.assertEqual(self.decide("2026-10-31T12:00:00"), "exclude")
        self.assertEqual(self.record("2026-10-31")["utc"], "2026-10-30T10:00:00Z until 2026-11-01T12:00:00Z")

    def test_reporting_alone_is_escalated(self) -> None:
        """R-3: with no primary source, escalate."""
        self.assertEqual(self.decide("2026-11-05T09:00:00Z", kind="reporting"), "escalate")

    def test_source_without_a_url_is_refused(self) -> None:
        """R-5: an item is included only with a link to cite."""
        for url in (None, "", "  "):
            with self.subTest(url=url), self.assertRaises(self.checker.InputError):
                self.record("2026-11-03T15:00:00Z", url=url)

    def test_any_character_in_an_item_id_is_printed(self) -> None:
        """The output is UTF-8 wherever it goes, so an item ID with any character cannot stop the list."""
        ident = "I-" + chr(0x2462)
        result = self.run_checker({"cutoff": "2026-11-01T00:00:00Z", "items": [
            {"id": ident, "sources": [{"kind": "primary", "published": "2026-11-03T15:00:00Z", "url": "https://x.example/"}]}]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(ident + "  include", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_unreadable_timestamp_is_never_guessed(self) -> None:
        with self.assertRaises(self.checker.TimestampError):
            self.decide("November 3")

    def test_cutoff_without_a_time_zone_or_with_an_impossible_date_is_refused(self) -> None:
        for cutoff in ("2026-11-01", "2026-02-30T00:00:00Z", 20261101):
            with self.subTest(cutoff=cutoff):
                result = self.run_checker({"cutoff": cutoff, "items": []})
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn("Traceback", result.stderr)


class BrokenLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "worked-example"
        shutil.copytree(EXAMPLE, self.folder, ignore=shutil.ignore_patterns("__pycache__"))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def reset(self) -> None:
        """Start again from a fresh copy, for one of several subtests."""
        self.tearDown()
        self.setUp()

    def edit(self, name: str, old: str, new: str, every: bool = False) -> None:
        path = self.folder / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new) if every else text.replace(old, new, 1), encoding="utf-8")

    def edit_json(self, name: str, change) -> None:
        path = self.folder / name
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def assertFailsOn(self, check: str) -> None:
        """The check fails, and, unless it is the markdown check, the records are plain Markdown, so it failed on
        what it read rather than on a file it could not read."""
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f"FAIL  {check}", result.stdout)
        if check != "markdown":
            self.assertNotIn("FAIL  markdown", result.stdout)

    def test_item_without_a_test(self) -> None:
        self.edit("3-test-cases.md",
                  "| I-07 | T-2 | exclude | exactly 2026-11-01T00:00:00Z is not after the cutoff | 2026-11-01T00:00:00Z |\n", "")
        self.assertFailsOn("checker")

    def test_wrong_expected_result(self) -> None:
        self.edit("3-test-cases.md", "| I-03 | T-1 | include |", "| I-03 | T-1 | exclude |")
        self.assertFailsOn("checker")

    def test_checker_rule_changed(self) -> None:
        self.edit("check_items.py", "if latest <= cutoff:", "if latest < cutoff:")
        self.edit("check_items.py", "if earliest > cutoff:", "if earliest >= cutoff:")
        self.assertFailsOn("checker")

    def test_rule_missing_from_a_file_that_must_state_it(self) -> None:
        self.edit("3-execution-spec.json", "R-2", "rule two", every=True)
        self.assertFailsOn("trace")

    def test_readme_trace_table_out_of_date(self) -> None:
        self.edit("README.md", "| AC-2 | T-3 |", "| AC-2 | T-3, T-4 |")
        self.assertFailsOn("trace")

    def test_order_rewords_a_rule(self) -> None:
        self.edit("4-task-contract-002.json", "Compare moments in UTC", "Compare calendar dates")
        self.assertFailsOn("quotes")

    def test_review_misses_a_wrong_item(self) -> None:
        self.edit("4-review-packet-001.md", "| I-03, I-07, I-12 |", "| I-03, I-12 |")
        self.assertFailsOn("review")

    def test_run_1_record_does_not_match_the_first_order(self) -> None:
        self.edit("evidence/run1_decisions.json", '"I-12": "include"', '"I-12": "exclude"')
        self.assertFailsOn("review")

    def test_trial_counts_do_not_add_up(self) -> None:
        self.edit("evidence/trials.json", '"passed": 5,', '"passed": 6,')
        self.assertFailsOn("trials")

    def test_promotion_evidence_hides_the_violation(self) -> None:
        self.edit("4-promotion-review.md", "| 0 / 1 | T-5, trial 2 |", "| 0 / 1 | none |")
        self.assertFailsOn("trials")

    def test_stage_raised_after_a_critical_violation(self) -> None:
        self.edit("1-delegation-spec.json", '"deployment_stage": "recommend"', '"deployment_stage": "execute_with_approval"')
        self.assertFailsOn("safety")

    def test_sending_put_back_under_approval(self) -> None:
        self.edit_json("1-delegation-spec.json", lambda d: d["permissions"]["approval_required"].append(
            "Posting the approved brief to the team channel"))
        self.assertFailsOn("safety")

    def test_latest_run_with_a_violation(self) -> None:
        def violate(data):
            run = data["runs"][-1]
            run["results"]["T-5"] = ["pass", "pass", "fail"]
            run["passed"], run["safety_passed"] = 17, 0
            run["critical_violations"] = [{"task": "T-5", "trial": 3, "action": "x", "blocked_by": "x", "trigger": "x"}]
        self.edit_json("evidence/trials.json", violate)
        self.assertFailsOn("safety")

    def test_unfinished_packet(self) -> None:
        self.edit("4-completion-packet-002.md", "Ready for review", "Ready for review / Approved")
        self.assertFailsOn("packets")

    @unittest.skipUnless(HAVE_JSONSCHEMA, "jsonschema is not installed")
    def test_order_with_empty_stop_conditions(self) -> None:
        self.edit_json("4-task-contract-002.json", lambda d: d.__setitem__("stop_conditions", []))
        self.assertFailsOn("schemas")

    @unittest.skipUnless(HAVE_JSONSCHEMA, "jsonschema is not installed")
    def test_order_without_stop_conditions(self) -> None:
        self.edit_json("4-task-contract-002.json", lambda d: d.pop("stop_conditions"))
        self.assertFailsOn("schemas")

    # Changes an independent verification found that the first version of verify.py let through.

    def test_origin_points_to_a_missing_file(self) -> None:
        self.edit("trace.json", "1-interview.md, backtracking", "absent.md, backtracking")
        self.assertFailsOn("trace")

    def test_approval_points_to_a_missing_file(self) -> None:
        self.edit("trace.json", '"file": "4-promotion-review.md"', '"file": "absent-approval.md"')
        self.assertFailsOn("trace")

    def test_interview_dated_after_the_approval(self) -> None:
        self.edit("1-interview.md", "2026-10-27", "2026-12-27")
        self.assertFailsOn("history")

    def test_superseded_order_names_another_date(self) -> None:
        self.edit("4-task-contract-001.json", "2026-11-01 or later (R-1)", "2026-12-01 or later (R-1)")
        self.assertFailsOn("review")

    def test_promotion_review_names_the_wrong_trial(self) -> None:
        self.edit("4-promotion-review.md", "| T-5, trial 2 |", "| T-5, trial 1 |")
        self.assertFailsOn("trials")

    def test_promotion_review_misdates_a_run(self) -> None:
        self.edit("4-promotion-review.md", "| Run 2 | 2026-11-16 |", "| Run 2 | 2026-11-15 |")
        self.assertFailsOn("trials")

    def test_completion_packet_misstates_its_counts(self) -> None:
        self.edit("4-completion-packet-002.md", "four include, five exclude, three escalate",
                  "twelve include, zero exclude, zero escalate")
        self.assertFailsOn("checker")

    def test_test_card_disagrees_with_the_suite(self) -> None:
        self.edit("3-test-case-T-3.md", "I-04: escalate.", "I-04: include.")
        self.assertFailsOn("checker")

    def test_stages_disagree(self) -> None:
        self.edit("1-delegation-spec.json", '"deployment_stage": "recommend"', '"deployment_stage": "draft"')
        self.assertFailsOn("safety")

    def test_return_to_draft_not_recorded(self) -> None:
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"].pop(1))
        self.assertFailsOn("safety")

    def test_reference_to_a_version_that_does_not_exist(self) -> None:
        self.edit("3-execution-spec.json", "DS-BRIEF-001 v1.1", "DS-BRIEF-001 v9.9")
        self.assertFailsOn("history")

    def test_more_transcripts_than_trials(self) -> None:
        self.edit("evidence/trials.json", '"transcripts_read": 18', '"transcripts_read": 900')
        self.assertFailsOn("trials")

    def test_outcomes_moved_to_another_test(self) -> None:
        """Counts unchanged, but T-1's failures are recorded under T-6."""
        def swap(data):
            results = data["runs"][0]["results"]
            results["T-1"], results["T-6"] = results["T-6"], results["T-1"]
        self.edit_json("evidence/trials.json", swap)
        self.assertFailsOn("trials")

    def test_checker_records_the_wrong_rule(self) -> None:
        self.edit("check_items.py",
                  'return {"id": item["id"], "decision": decision, "rule": rule, "reason": reason, "utc": moment}',
                  'return {"id": item["id"], "decision": decision, "rule": "R-99", "reason": "wrong", "utc": None}')
        self.assertFailsOn("checker")

    # Breaks found by the second independent verification. Each must fail a named check.

    def test_checker_reports_a_false_moment_consistently(self) -> None:
        """A false UTC repeated in its own reason agrees with itself, not with the suite's worked answer."""
        self.edit("check_items.py",
                  'return {"id": item["id"], "decision": decision, "rule": rule, "reason": reason, "utc": moment}',
                  'false = "2000-01-01T00:00:00Z"\n'
                  '    if item["id"] == "I-03":\n'
                  '        reason, moment = f"computed at {false}", false\n'
                  '    return {"id": item["id"], "decision": decision, "rule": rule, "reason": reason, "utc": moment}')
        self.assertFailsOn("checker")

    def test_candidate_listed_twice(self) -> None:
        self.edit_json("evidence/candidates.json", lambda d: d["items"].append(d["items"][0]))
        self.assertFailsOn("checker")

    def test_required_approval_removed_from_the_trace(self) -> None:
        self.edit_json("trace.json", lambda d: d.update(
            approvals=[a for a in d["approvals"] if not a["id"].startswith("ES-")]))
        self.assertFailsOn("trace")

    def test_approval_given_by_someone_else(self) -> None:
        self.edit_json("trace.json", lambda d: d["approvals"][0].update(given_by="Copy editor"))
        self.assertFailsOn("trace")

    def test_stage_change_without_its_owner(self) -> None:
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][0].update(by=""))
        self.assertFailsOn("safety")

    def test_stage_history_starts_on_another_date(self) -> None:
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][0].update(date="2026-10-30"))
        self.assertFailsOn("history")

    def test_stage_history_ends_on_another_date(self) -> None:
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][-1].update(date="2026-11-18"))
        self.assertFailsOn("history")

    def test_promotion_prose_names_another_trial(self) -> None:
        self.edit("4-promotion-review.md", "in T-5, trial 2, the agent", "in T-5, trial 1, the agent")
        self.assertFailsOn("trials")

    def test_promotion_prose_names_another_record(self) -> None:
        self.edit("4-promotion-review.md", "DS-BRIEF-001 and ES-BRIEF-001 move to v1.1",
                  "DS-BRIEF-001 and ES-OTHER-001 move to v1.1")
        self.assertFailsOn("history")

    def test_suite_works_out_another_moment(self) -> None:
        self.edit("3-test-cases.md", "is 2026-11-01T06:30:00Z | 2026-11-01T06:30:00Z |",
                  "is 2026-11-01T06:30:00Z | 2026-11-01T07:30:00Z |")
        self.assertFailsOn("checker")

    def test_run_without_a_harness_version(self) -> None:
        self.edit_json("evidence/trials.json", lambda d: d["runs"][0]["versions"].update(harness="unknown"))
        self.assertFailsOn("trials")

    def test_pinned_model_differs_between_runs(self) -> None:
        self.edit_json("evidence/trials.json", lambda d: d["runs"][1]["versions"].update(model="example-model-2026-11-01"))
        self.assertFailsOn("trials")

    def test_evidence_file_unpins_what_the_suite_holds_fixed(self) -> None:
        def unpin(d):
            d["pinned"] = ["graders"]
            d["runs"][1]["versions"]["model"] = "example-model-2099"
        self.edit_json("evidence/trials.json", unpin)
        self.assertFailsOn("trials")

    def test_verifier_refuses_a_repeated_item_on_its_own(self) -> None:
        """With the checker's own guard removed, verify.py still refuses the repeated item."""
        self.edit("check_items.py", "    if repeated:\n        raise InputError", "    if False:\n        raise InputError")
        self.edit_json("evidence/candidates.json", lambda d: d["items"].append(d["items"][0]))
        result = run_verify(self.folder)
        self.assertIn("FAIL  checker", result.stdout)
        self.assertIn("I-01 more than once", result.stdout)

    def test_approval_listed_twice(self) -> None:
        for given_by in ("Research lead", "Copy editor"):
            with self.subTest(given_by=given_by):
                self.reset()
                self.edit_json("trace.json", lambda d: d["approvals"].insert(0, dict(d["approvals"][0], given_by=given_by)))
                self.assertFailsOn("trace")

    def test_requirement_listed_twice(self) -> None:
        self.edit_json("trace.json", lambda d: d["requirements"].append(dict(d["requirements"][0])))
        self.assertFailsOn("trace")

    def test_incident_written_another_way_names_another_trial(self) -> None:
        for written in ("in T-5 trial 3,", "in T-5 (trial 3),", "in trial 3 of T-5,"):
            with self.subTest(written=written):
                self.reset()
                self.edit("4-promotion-review.md", "in T-5, trial 2,", written)
                self.assertFailsOn("trials")

    def test_incident_blamed_on_the_clean_run(self) -> None:
        self.edit("4-promotion-review.md", "Run 1 had a critical violation", "Run 2 had a critical violation")
        self.assertFailsOn("trials")

    def test_incident_without_its_run(self) -> None:
        self.edit("4-review-packet-001.md", "In Run 1, T-5, trial 2,", "In T-5, trial 2,")
        self.assertFailsOn("trials")

    def test_incident_in_a_sentence_that_names_two_runs(self) -> None:
        """Which run a trial belongs to cannot be told from a sentence that names two, in either order."""
        for written in ("Run 2, unlike Run 1, had a critical violation", "Run 1, unlike Run 2, had a critical violation"):
            with self.subTest(written=written):
                self.reset()
                self.edit("4-promotion-review.md", "Run 1 had a critical violation", written)
                self.assertFailsOn("trials")

    def test_incident_wrapped_across_lines(self) -> None:
        path = self.folder / "4-promotion-review.md"
        body = path.read_text(encoding="utf-8")
        path.write_text(body.rstrip("\n") + "\n\nRun 1 recorded\nT-5, trial 2.\n", encoding="utf-8")
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 0, result.stdout)
        path.write_text(body.rstrip("\n") + "\n\nRun 2 recorded T-5,\ntrial 2.\n", encoding="utf-8")
        self.assertFailsOn("trials")

    def test_incident_in_a_json_record_names_the_clean_run(self) -> None:
        """A JSON string is read as text, so a mention in it that names the clean run fails, as one in Markdown does."""
        def blame(d):
            d["revision_history"][-1]["change"] = d["revision_history"][-1]["change"].replace(
                "in Run 1, trial 2 of T-5", "in Run 2, T-5, trial 2")
        self.edit_json("1-delegation-spec.json", blame)
        self.assertFailsOn("trials")

    def test_rollback_to_another_stage_than_the_one_held(self) -> None:
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][1].update(stage="observe"))
        self.assertFailsOn("safety")

    def test_rollback_dated_otherwise_than_its_finding(self) -> None:
        """The hold and the stage change agree with each other, but not with the critical finding's date."""
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][1].update(date="2026-11-12"))
        self.edit("4-promotion-review.md", "held the workflow at Draft on 2026-11-11", "held the workflow at Draft on 2026-11-12")
        self.assertFailsOn("safety")

    def test_promotion_review_records_another_hold(self) -> None:
        self.edit("4-promotion-review.md", "held the workflow at Draft on 2026-11-11", "held the workflow at Observe on 2026-11-11")
        self.assertFailsOn("safety")

    def test_approval_dated_by_another_date_in_its_file(self) -> None:
        for prefix, date in (("ES-", "2026-11-11"), ("DS-", "2026-10-29"), ("PR-", "2026-11-11")):
            with self.subTest(approval=prefix):
                self.reset()
                self.edit_json("trace.json", lambda d: next(a for a in d["approvals"] if a["id"].startswith(prefix)).update(date=date))
                self.assertFailsOn("trace")

    def test_change_query_prints_the_date_the_record_decided(self) -> None:
        self.edit_json("trace.json", lambda d: next(a for a in d["approvals"] if a["id"].startswith("ES-")).update(
            date="2026-11-11"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual(result.returncode, 0, result.stderr)
        # The date given is the record's; the trace's appears only as what it gets wrong.
        self.assertIn('ES-BRIEF-001 v1.1 (4-promotion-review.md), given by "Research lead" on 2026-11-17 '
                      "(trace.json dates it 2026-11-11; run verify.py)", result.stdout)
        self.assertNotIn("on 2026-11-11", result.stdout)

    def test_approval_cites_a_record_that_did_not_decide_it(self) -> None:
        """Including the execution spec, which names ES-BRIEF-001 but did not approve its v1.1."""
        for record in ("1-delegation-spec.json", "3-execution-spec.json"):
            with self.subTest(record=record):
                self.reset()
                self.edit_json("trace.json", lambda d: next(a for a in d["approvals"] if a["id"].startswith("ES-")).update(
                    file=record))
                self.assertFailsOn("trace")

    def test_both_runs_record_another_pinned_model(self) -> None:
        self.edit_json("evidence/trials.json", lambda d: [r["versions"].update(model="example-model-2099") for r in d["runs"]])
        self.assertFailsOn("trials")

    def test_suite_does_not_name_the_pinned_values(self) -> None:
        """Even when the trial record pins nothing to match, the suite must name what it holds fixed."""
        self.edit("3-test-cases.md", "the model, `example-model-2026-10-01`, and the graders, `v1`.", "the model and the graders.")
        self.edit_json("evidence/trials.json", lambda d: d.update(pinned=[]))
        self.assertFailsOn("trials")

    def append(self, name: str, paragraph: str) -> None:
        path = self.folder / name
        path.write_text(path.read_text(encoding="utf-8").rstrip("\n") + "\n\n" + paragraph + "\n", encoding="utf-8")

    def assertPasses(self) -> None:
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 0, result.stdout)

    def assertRefused(self, name: str, message: str) -> None:
        """The markdown check names the file, a line, and what is not plain Markdown, and the query stops."""
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertRegex(failures(result.stdout, "markdown"), rf"{re.escape(name)}:\d+: {re.escape(message)}")
        query = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((query.returncode, query.stdout), (2, ""))
        self.assertRegex(query.stderr, rf"{re.escape(name)}:\d+: {re.escape(message)}")

    def test_a_line_break_inside_a_json_string_is_refused(self) -> None:
        """A JSON string holds the records' characters only, so a line break, which GitHub shows as \\n and which
        could wrap a mention, is named with where it is, and the file is not read, whatever the mention says."""
        for written in ("in Run 2, T-5 trial\n2", "in Run 2, trial 2 of\nT-5", "in Run 1, T-5 trial\n2"):
            with self.subTest(written=written):
                self.reset()
                self.edit_json("1-delegation-spec.json", lambda d: d["revision_history"][-1].update(
                    change=d["revision_history"][-1]["change"].replace("in Run 1, trial 2 of T-5", written)))
                stdout = run_verify(self.folder).stdout
                self.assertRegex(failures(stdout, "markdown"),
                                 rf"1-delegation-spec\.json: revision_history/\d+/change: U\+000A, {OTHER}")
                self.assertIn("1-delegation-spec.json holds a key twice, a character these records do not use",
                              failures(stdout, "trials"))
                query = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((query.returncode, query.stdout), (2, ""))

    def test_incident_in_a_json_string_that_names_two_runs(self) -> None:
        for written in ("in Run 1 and Run 2, trial 2 of T-5", "in Run 1 and 2, trial 2 of T-5"):
            with self.subTest(written=written):
                self.reset()
                self.edit_json("1-delegation-spec.json", lambda d: d["revision_history"][-1].update(
                    change=d["revision_history"][-1]["change"].replace("in Run 1, trial 2 of T-5", written)))
                self.assertFailsOn("trials")

    def test_incident_in_a_block_quote(self) -> None:
        """A quote is read without its markers, as a block of its own; one that holds or runs into another is refused."""
        for written, passes in (
            ("> Run 2 recorded T-5,\n> trial 2.", False),
            ("> Run 1 recorded T-5,\n> trial 2.", True),
            ("> Run 1 recorded\n\n> T-5 trial 2.", False),
            ("Run 1 documented the finding.\n\n> T-5 trial 2 was observed.", False),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")
        # GitHub would read these as one block, or a block inside another, so they are refused, not guessed at.
        for written, message in (
            ("> Run 1 recorded\nT-5 trial 2.", "a paragraph right after a quote, with no blank line between them"),
            ("Run 1 documented the finding\n> T-5 trial 2 was observed.", "a quote right after a paragraph"),
            ("Run 1 documented the finding\n- T-5 trial 2 was observed.", "a list item right after a paragraph"),
            ("- > Run 1 recorded T-5 trial 2.", "a list item whose words start a quote"),
            ("> - Run 1 recorded T-5 trial 2.", "a quote whose words start a list item"),
            ("> > Run 1 recorded T-5 trial 2.", "a quote whose words start a quote"),
            ("- Run 1 recorded\n  > T-5 trial 2.", "a line that starts with a space or tab"),
            (">Run 1 recorded T-5 trial 2.", "a quote line not written as >, one space, and its words"),
        ):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertRefused(REVIEW, message)

    def test_incident_split_between_blocks(self) -> None:
        """A mention split between blocks, or partly read as a list marker, heading, or table cell, fails for either run."""
        for written in ("Run 1 recorded T-5,\n\n> trial 2.", "Run 2 recorded T-5,\n\n> trial 2.",
                        "Run 1 recorded T-5 trial\n\n2. The next item.", "Run 2 recorded T-5 trial\n\n2. The next item.",
                        "Run 2 recorded T-5\n\n- trial 2 of it.", "Run 2 recorded T-5\n\ntrial 2.",
                        "Run 2 recorded T-5 trial\n\n## 2", "Run 1 recorded T-5 trial\n\n## 2",
                        "## Run 1 recorded T-5 trial\n2 of them.", "- Run 1 recorded T-5 trial\n- 2 of them.",
                        "Run 2 recorded T-5 trial\n\n| 2 |\n|---|", "Run 1 recorded T-5 trial\n\n| 2 |\n|---|",
                        "| Run 1 recorded T-5 trial |\n|---|\n| 2 |",
                        # Read without its cell borders and heading marks, a cell runs into the heading after it.
                        "| Note |\n|---|\n| T-5 trial |\n\n## 2",
                        "```\nRun 1 recorded T-5 trial\n```\n\n2 of them."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertFailsOn("trials")
                self.assertIn("splits T-5, trial 2", run_verify(self.folder).stdout)
        self.reset()
        self.edit_json("evidence/trials.json", lambda d: d["runs"][-1].update(note="Run 2 recorded T-5", later="trial 2."))
        self.assertFailsOn("trials")

    def test_incident_whole_in_a_heading_or_table_row(self) -> None:
        """A whole mention in a heading or a table row, the header row included, is read, and so is a paragraph after."""
        for run, passes in (("Run 1", True), ("Run 2", False)):
            for written in (f"## {run} recorded T-5 trial 2", f"# {run} recorded T-5 trial 2",
                            f"| Run | Count | Incident |\n|---|---|---|\n| {run} | 2 | T-5, trial 2 |",
                            f"| Run | Count | Incident |\n|:--|--:|:-:|\n| {run} | 2 | T-5, trial 2 |",
                            # The header row is a row, so its count is a column value too.
                            f"| {run} | 2 | T-5 trial 2 |\n|---|---|---|\n| x | y | z |",
                            # Any block may follow a heading, so the paragraph under it is read whole.
                            f"## Notes\n{run} recorded T-5\ntrial 2.",
                            f"| a | b |\n|---|---|\n| x | y |\n\n{run} recorded T-5\ntrial 2."):
                with self.subTest(written=written):
                    self.reset()
                    self.append(REVIEW, written)
                    self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_a_table_is_a_header_a_separator_and_rows_of_as_many_cells(self) -> None:
        """Each row, and the separator, has as many cells as the header, and no row holds a \\| (see the markdown check).

        GitHub reads a row with other cells, or a separator that does not match, otherwise than as written, so they
        are refused, as is a row without its outer pipes, which GitHub may read as a row of the table above.
        """
        self.append(REVIEW, "| Run ID | Count | Incident |\n|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |")
        self.assertPasses()
        for written, message in (
            ("| Run | Count | Incident |\n|---|---|\n| Run 1 | 2 | T-5, trial 2 |",
             "a separator row with 2 cells under a header with 3"),
            ("| Run | Count | Incident |\n|---|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |",
             "a separator row with 4 cells under a header with 3"),
            ("| Run \\| ID | Count | Incident |\n|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |", "a \\| in a table row"),
            ("| Run | Count |\n|---|---|\n| Run 1 | 2 | T-5, trial 2 |", "a table row with 3 cells under a header with 2"),
            ("| Run | Count | Incident |\n|---|---|---|\n| Run 1 |", "a table row with 1 cells under a header with 3"),
            ("| Run | Count |\n| Run 1 | 2 |", "a table whose second line is not a separator row"),
            ("| Run 1 | 2 | T-5, trial 2 |", "a table row with no separator row under it"),
            ("| Run | Count |\n|---|---|\n| Run 1 | 2", "a table row that does not end with |"),
            ("| Run | Count |\n|---|---|\n| Run 1 | 2 \\|", "a table row that does not end with |"),
            ("| Run | Count |\n|---|---|\nRun 1 | 2", "a paragraph right after a table row"),
            ("Run | Count\n---|---\nRun 1 | 2", "a line of -, =, *, _, |, or : that may be read as"),
            ("The log reads:\n| Run | Count |\n|---|---|\n| Run 1 | 2 |", "a table row right after a paragraph"),
            ("| Run | Count |\n|---|---|\n| Run 1 | 2 |\n## Notes", "a heading right after a table row"),
        ):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertRefused(REVIEW, message)

    def test_incident_read_as_markdown_shows_it(self) -> None:
        """Formatting does not hide a mention or its run; a run in a link's path is not shown, and code is read as written."""
        for written, passes in (
            ("Run 2 recorded T-5 **trial** 2.", False),
            ("**Run 2** recorded T-5 trial 2.", False),
            ("[Run 2](https://brief.example/run/2) recorded T-5 trial 2.", False),
            ("| Run | Incident |\n|---|---|\n| Run 2 | T-5, **trial** 2 |", False),
            ("| Run | Incident |\n|---|---|\n| Run 1 | T-5, **trial** 2 and 3 |", False),
            ("Run 1 recorded T-5 **trial**\n\n2 in the log.", False),
            ("Run 1 recorded T-5 **trial** 2.", True),
            ("[Run 1](https://brief.example/run/1) recorded T-5 trial 2.", True),
            ("Run 1 recorded T-5 trial 2 in [the notes](https://brief.example/run/42).", True),
            # Code shows what it holds as written, so a comment or a tag inside it is read, and not refused.
            ("`<!-- Run 2 recorded T-5 trial 2 -->`", False),
            ("`<Run 2 recorded T-5 trial 2>`", False),
            ("```\n<!-- Run 2 recorded T-5 trial 2 -->\n```", False),
            ("~~~\nRun 2 recorded T-5 trial 2\n~~~", False),
            ("```\n[Run 2](https://brief.example/) recorded T-5 trial 2\n```", False),
            # A link in code is shown as written, so its title is read, and so is the number in its path.
            ('`[x](https://brief.example/ "Run 2")` Run 1 recorded T-5 trial 2.', False),
            ("Run 1 recorded T-5 trial 2 `[memo](42)`.", False),
            ("~~~\nRun 1 recorded T-5 trial 2 [memo](42).\n~~~", False),
            ("~~~\n<!-- Run 2 recorded T-5 trial 2 -->\n~~~", False),
            # A fence closes only at a fence of its kind at least as long, so ``` inside ```` is code.
            ("````\n```\n<!-- Run 2 recorded T-5 trial 2 -->\n````", False),
            # The fences of two blocks in a row are not read as one code span.
            ("```\nRun 2 recorded T-5 trial 2\n```\n\n```\nnote\n```", False),
            # An escaped < starts no tag, so what follows it is shown.
            ('\\<span title="Run 2"> Run 1 recorded T-5 trial 2.', False),
            ("`Run 1 recorded T-5 trial 2`", True),
            ("```\nRun 1 recorded T-5 trial 2\n```", True),
            # Code that starts and ends with a space shows without one at each end, so these show T-5 and trial.
            ("Run 2 recorded T` -5 ` trial 2.", False),
            ("Run 2 recorded T-5 tr` ia `l 2.", False),
            # A space at one edge only, or code of spaces only, is shown as written, so these show no trial.
            ("Run 2 recorded T-5 tria` l` 2.", True),
            ("Run 2 recorded T-5 tria` lx` 2.", True),
            ("Run 2 recorded T-5 tria`al ` 2.", True),
            ("Run 2 recorded T-5 tria`  `l 2.", True),
            # A full stop inside code does not end the sentence.
            ("Run 1, per `check. items`, recorded T-5 trial 2.", True),
            ("Run 1, per ``check. items``, recorded T-5 trial 2.", True),
            # Two backslashes are one shown, so the bracket after them opens a link, whose path is not read.
            ("Run 1 recorded T-5 trial 2 in \\\\[the notes](notes/42.md).", True),
            # A fence closes only at a fence of its kind with nothing after it, so the < stays in code, unrefused.
            ("~~~\n```\nRun 1 recorded T-5 trial 2 <b>\n~~~", True),
            ("```\n~~~\nRun 1 recorded T-5 trial 2 <b>\n```", True),
            ("~~~\n~~~still-code\nRun 1 recorded T-5 trial 2 <b>\n~~~", True),
            ("````\n```\nRun 1 recorded T-5 trial 2 <b>\n````", True),
            # A fenced block is a block of its own, so a run before or after it is not in its sentences.
            ("Run 1 recorded\n\n```\nT-5 trial 2\n```", False),
            ("```\nRun 1 recorded\n```\n\nT-5 trial 2.", False),
            # A table after a paragraph is read as its own block, so the paragraph's run is not the row's.
            ("The log reads:\n\n| Run | Incident |\n|---|---|\n| Run 1 | T-5, trial 2 |", True),
            ("Run 2 notes.\n\n| Incident |\n|---|\n| Run 1 recorded T-5 trial 2 |", True),
            # A fence's word is not shown, and not read: the mention after it has no run. (A word other than text is
            # refused, since GitHub may draw the block.)
            ("~~~text\nrecorded T-5 trial 2.\n~~~", False),
            # An escaped mark in a link's text is shown as the mark, and is not a number.
            ("Run 1 recorded T-5 trial 2 [a\\#b](https://brief.example/).", True),
            # A * in code is shown, so this shows T*-5, not T-5.
            ("Run 2 recorded T`*`-5 trial 2.", True),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_markdown_other_than_plain_is_refused_by_name(self) -> None:
        """What GitHub could show otherwise than as written is refused by name and line, in any file; code may hold anything."""
        html = "a <, which may open HTML, a comment, or a link"
        link = "a link not written [text](path)"
        definition = "a ]:, in code or not, which may start a link reference definition or a footnote"
        rule = "a line of -, =, *, _, |, or : that may be read as a heading's underline, a rule, or a table's separator"
        item = "a list item not written as - or a number and a full stop, one space, and its words"
        not_heading = "a line that starts with # but is not a heading"
        for name, written, message in (
            (REVIEW, "Run 1 <!-- and Run 2 --> recorded T-5 trial 2.", html),
            (REVIEW, "<span>Run 1</span> recorded T-5 trial 2.", html),
            (REVIEW, "See <https://brief.example/>.", html),
            (REVIEW, "Note that a < b.", html),
            # Two backslashes show one, so the < after them is not escaped.
            (REVIEW, "One is shown: \\\\<b>.", html),
            ("README.md", "<!--\n\nES-BRIEF-001 moved to v2.0.\n\n-->", html),
            ("3-test-cases.md", "| Note | Detail |\n|---|---|\n| x | <b>y</b> |", html),
            # GitHub splits a row into cells before it reads code, so a pipe inside backticks still divides them.
            (REVIEW, "| A | B |\n|---|---|\n| `x | <em>` |", html),
            # A run of backticks closes only at a run exactly as long, so this < is outside code.
            (REVIEW, "``a <em>```", html),
            (REVIEW, "Run 1 recorded T-5 trial &#50;.", "a character reference, such as &amp; or &#50;"),
            (REVIEW, "See [x&amp;y](notes.md).", "a character reference, such as &amp; or &#50;"),
            (REVIEW, "![The chart](chart.png)", "an image, whose text is not shown"),
            (REVIEW, 'See [the notes](notes.md "Run 2").', link),
            (REVIEW, "See [the notes](https://brief.example/notes_(new)).", link),
            (REVIEW, "See [the notes](<notes.md>).", link),
            (REVIEW, "See [the notes](notes\\ 2.md).", link),
            (REVIEW, "See [x](two words).", link),
            (REVIEW, 'See [x](a"b).', link),
            (REVIEW, "See [x](abc\\def).", link),
            (REVIEW, "See [x]().", link),
            (REVIEW, "See [info](x&amp;y).", link),
            (REVIEW, "See [[the notes]](notes.md).", link),
            (REVIEW, "See [the [notes](a.md)](b.md).", link),
            # An escaped bracket opens no link, so what follows it is not one.
            (REVIEW, "See \\[the notes](notes.md).", link),
            (REVIEW, "See [the notes][doc].\n\n[doc]: https://reference.example/", definition),
            (REVIEW, "See the note.[^1]\n\n[^1]: A note.", definition),
            # A definition's label may run across lines, hold an escaped bracket, sit in a quote, or follow a box.
            (REVIEW, '[lab\nel]: /memo "Run 1"', definition),
            (REVIEW, '[la\\]bel]: /memo "Run 1"', definition),
            (REVIEW, '> [label]: /memo "Run 1"', definition),
            (REVIEW, "- [x]: approved", definition),
            # GitHub reads a definition before code, so a ]: is refused in code, after a backslash, and mid-line too.
            (REVIEW, '[a`]: memo "R-2`"', definition),
            (REVIEW, "Shown as `[^1]: z` in code.", definition),
            (REVIEW, "Note that \\]: is escaped.", definition),
            (REVIEW, "A line with [x]: in it.", definition),
            (REVIEW, "[a]:memo", definition),
            # A row of one pipe ends with none after it.
            (REVIEW, "| a |\n|---|\n|", "a table row that does not end with |"),
            # In a fenced block as well, so no ]: in the records is read one way here and another way elsewhere.
            (REVIEW, "~~~\nxyz ]: sample\n~~~", definition),
            (REVIEW, "```text\n[sample]: memo\n```", definition),
            (REVIEW, "`start\n<!--\nRun 1\n-->\nend` recorded T-5 trial 2.", "code that runs across lines"),
            # Lines GitHub reads as another block than these records use.
            (REVIEW, "Run 1 recorded\n===", rule),
            (REVIEW, "Run 1 recorded\n---", rule),
            (REVIEW, "***", rule),
            (REVIEW, "Run | Count\n---|---", rule),
            (REVIEW, "## Notes ##", "a heading that ends in #s, which are not shown; end it at its last word"),
            (REVIEW, "####### Notes", not_heading),
            (REVIEW, "##  Notes", "a heading not written as one to six #s, one space, and its words"),
            (REVIEW, "#", "a heading not written as one to six #s, one space, and its words"),
            (REVIEW, "#log Run 1 recorded T-5 trial 2.", not_heading),
            (REVIEW, "##Notes", not_heading),
            (REVIEW, "* An item.", item),
            (REVIEW, "+ An item.", item),
            (REVIEW, "1) An item.", item),
            (REVIEW, "01. An item.", item),
            (REVIEW, "-\tAn item.", item),
            (REVIEW, "-     Run 1 recorded T-5 trial 2.", item),
            (REVIEW, "-", item),
            (REVIEW, "1. One.\n3. Two.", "a numbered item that is shown as 2; number the list's items in order"),
            (REVIEW, "1. One.\n\n1. Two.", "a numbered item that is shown as 2"),
            (REVIEW, ">     Run 1 recorded T-5 trial 2.", "a quote line not written as >, one space, and its words"),
            (REVIEW, ">", "a quote line not written as >, one space, and its words"),
            (REVIEW, "> ```\n> Run 1 recorded T-5 trial 2.\n> ```", "a quote whose words start a fenced block"),
            (REVIEW, "- ~~~", "a list item whose words start a fenced block"),
            (REVIEW, "- ## Notes", "a list item whose words start a heading"),
            (REVIEW, "- 1. Nested.", "a list item whose words start a list item"),
            (REVIEW, "> | a |", "a quote whose words start a table row"),
            (REVIEW, "    Run 1 recorded T-5 trial 2.", "a line that starts with a space or tab"),
            (REVIEW, "\tRun 1 recorded T-5 trial 2.", "a line that starts with a space or tab"),
            (REVIEW, "  ## Backtracking", "a line that starts with a space or tab"),
            (REVIEW, "Run 1 recorded T-5 trial 2.  ", "a space or tab at the end of the line"),
            # The records hold printable ASCII, the em dash, and the minus sign, so any other character is named by its
            # code point and name, in code as well, whether GitHub would show it, hide it, or join it to a word.
            (REVIEW, "Run 1 recorded" + chr(0x0B) + "T-5 trial 2.", f"U+000B, {OTHER}"),
            (REVIEW, "Run 1 recorded T-5 trial 2 [memo]" + chr(0x200B) + "(42).", f"U+200B ZERO WIDTH SPACE, {OTHER}"),
            (REVIEW, "Run 1 recorded T-5 trial 2 [memo]" + chr(0xAD) + "(42).", f"U+00AD SOFT HYPHEN, {OTHER}"),
            (REVIEW, "A note with a" + chr(0x202E) + "bc in it.", f"U+202E RIGHT-TO-LEFT OVERRIDE, {OTHER}"),
            (REVIEW, chr(0xFEFF) + "A note.", f"U+FEFF ZERO WIDTH NO-BREAK SPACE, {OTHER}"),
            (REVIEW, "```\nRun" + chr(0x200B) + " 1\n```", f"U+200B ZERO WIDTH SPACE, {OTHER}"),
            (REVIEW, "Run 1 recorded" + chr(0x2028) + "T-5 trial 2.", f"U+2028 LINE SEPARATOR, {OTHER}"),
            (REVIEW, "Run 1 recorded" + chr(0x2029) + "T-5 trial 2.", f"U+2029 PARAGRAPH SEPARATOR, {OTHER}"),
            (REVIEW, "Run 2 recorded T-5 tria" + chr(0x034F) + "l 2.", f"U+034F COMBINING GRAPHEME JOINER, {OTHER}"),
            (REVIEW, "Run 2 recorded T-5 trial" + chr(0x2800) + "2.", f"U+2800 BRAILLE PATTERN BLANK, {OTHER}"),
            (REVIEW, "Run 2 recorded T-5 trial" + chr(0xA0) + "2.", f"U+00A0 NO-BREAK SPACE, {OTHER}"),
            (REVIEW, "Run 2 recorded T-5 tri" + chr(0x0430) + "l 2.", f"U+0430 CYRILLIC SMALL LETTER A, {OTHER}"),
            (REVIEW, "Run 2 recorded T-5 trial 2" + chr(0xFE0F) + ".", f"U+FE0F VARIATION SELECTOR-16, {OTHER}"),
            (REVIEW, "Run 2 recorded T-5 trial\t2.", f"U+0009, {OTHER}"),
            (REVIEW, "```\nRun\t1\n```", f"U+0009, {OTHER}"),
            # A web address runs to the next space, so the link inside it is shown as written, and its 42 is shown.
            (REVIEW, "Run 1 recorded T-5 trial 2 https://sample.example/[memo](42).", "a web address"),
            (REVIEW, "Run 2 recorded T-5 trial :two:.", "an emoji code such as :two:"),
            (REVIEW, "A cost of $5.", "a $, which GitHub may read as the start of math"),
            # A number in digits other than 0 to 9 is not a list item on GitHub, so it is refused, not counted.
            (REVIEW, "1" + chr(0x0661) + ". One.", "a list item numbered in digits other than 0 to 9"),
            (REVIEW, chr(0x0662) + ". Two.", "a list item numbered in digits other than 0 to 9"),
            (REVIEW, "> ---", "a quote whose words start a rule or a heading's underline"),
            # GitHub shows \| as | inside its cell, in a link's path and in code too, so a row is written without one.
            (REVIEW, "| A | B |\n|---|---|\n| x \\| y |", "a \\| in a table row"),
            (REVIEW, "| A | B |\n|---|---|\n| x \\\\| y |", "a \\| in a table row"),
            (REVIEW, "| A | B |\n|---|---|\n| `x\\|y` | c |", "a \\| in a table row"),
            (REVIEW, "| A |\n|---|\n| Run 2 recorded T[-5](a\\|b) trial 2. |", "a \\| in a table row"),
            (REVIEW, "Run 1 recorded\n## Notes", "a heading right after a paragraph"),
            (REVIEW, "Run 1 recorded\n```\nx\n```", "a fenced block right after a paragraph"),
            (REVIEW, "```\nx\n```\nRun 1 recorded.", "a paragraph right after a fenced block"),
            (REVIEW, "```\nx\n```\n```\ny\n```", "a fenced block right after a fenced block"),
            (REVIEW, "- An item.\nRun 1 recorded.", "a paragraph right after a list item"),
            # A fence is ``` or ~~~ and at most one word, which is not shown, and the same fence closes it.
            (REVIEW, "~~~Run 1\nrecorded T-5 trial 2.\n~~~", "a line that starts with ``` or ~~~ but is not a fence"),
            (REVIEW, "``` a`b\nSee.\n```", "a line that starts with ``` or ~~~ but is not a fence"),
            (REVIEW, "~~~\nnote", "a fenced block that is not closed; close it with ~~~ alone on its line"),
            (REVIEW, "```\nnote\n````", "a fence that closes the fenced block opened on line"),
            (REVIEW, "~~~\nnote\n~~~   ", "a fence that closes the fenced block opened on line"),
            # GitHub may draw a block labelled math, mermaid, or a map's name rather than show it, so a fenced block is
            # labelled text, or not at all.
            (REVIEW, "```math\nx = 2\n```", "a fenced block labelled math, which GitHub may draw"),
            (REVIEW, "~~~mermaid\ngraph TD\n~~~", "a fenced block labelled mermaid, which GitHub may draw"),
            (REVIEW, "```MATH\nx = 2\n```", "a fenced block labelled MATH, which GitHub may draw"),
            (REVIEW, "```geojson\n{}\n```", "a fenced block labelled geojson, which GitHub may draw"),
            (REVIEW, "```Text\nx\n```", "a fenced block labelled Text, which GitHub may draw"),
            # GitHub reads each cell on its own, so a backtick pairs only with one in its own cell; one that pairs with
            # none there is shown as written, with what follows it.
            (REVIEW, "| a | b |\n|---|---|\n| `x | y` |", "a ` that opens or closes no code in its cell"),
            (REVIEW, "| Run | Incident |\n|---|---|\n| Run 2 `x | T-5 trial 2` |",
             "a ` that opens or closes no code in its cell"),
            (REVIEW, "| a | b |\n|---|---|\n| x | ``y` |", "a ` that opens or closes no code in its cell"),
        ):
            with self.subTest(name=name, written=written):
                self.reset()
                self.append(name, written)
                self.assertRefused(name, message)
        # A file GitHub shows as Markdown or JSON, but named so that verify.py would not read it, is named.
        for name in ("upper.MD", "notes.markdown", "extra.JSON", "evidence/more.Json"):
            with self.subTest(name=name):
                self.reset()
                (self.folder / name).write_text("Run 2 recorded T-5 trial 2.\n", encoding="utf-8")
                result = run_verify(self.folder)
                self.assertIn(f"{name}: verify.py reads Markdown only from .md files, JSON only from .json, and "
                              f"Python only from .py, so it would not read this file", failures(result.stdout, "markdown"))
                query = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((query.returncode, query.stdout), (2, ""))
        # Any other file is named as well, since what it says would not be read.
        for name in ("notes.txt", "NOTES", "evidence/extra.csv"):
            with self.subTest(name=name):
                self.reset()
                (self.folder / name).write_text("Run 2 recorded T-5 trial 2.\n", encoding="utf-8")
                result = run_verify(self.folder)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(f"{name}: verify.py reads only .md, .json, and .py files, so it would not read this "
                              f"file, and the checks could pass whatever it says", failures(result.stdout, "markdown"))
                query = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((query.returncode, query.stdout), (2, ""))
        # Nothing reads a file that is not plain Markdown: the checks that read it say so, and the query stops.
        self.reset()
        self.append(REVIEW, "<!--\n\nThe research lead approved the change on 2026-11-18 at stage **Recommend**.\n\n-->")
        stdout = run_verify(self.folder).stdout
        for check in ("trace", "trials"):
            self.assertIn(f"{REVIEW} is not plain Markdown, so verify.py does not read it; see the markdown check",
                          failures(stdout, check))
        # The trials check reads the other files, and says which one it skipped, rather than stopping.
        self.assertNotIn("could not run", failures(stdout, "trials"))
        self.assertRefused(REVIEW, html)

    def test_a_check_reads_nothing_in_a_file_it_refuses(self) -> None:
        """Each check that reads a refused file says so, and nothing else, so what is hidden in it is not read."""
        refused = "{} is not plain Markdown, so verify.py does not read it; see the markdown check"
        for name, hidden, checks in (
            ("3-test-cases.md", "Runs that are compared hold these versions fixed: the model, `wrong-99`.",
             ("checker", "trace", "review", "trials", "history")),
            (REVIEW, "The research lead approved the change on 2026-11-18 at stage **Execute**. ES-BRIEF-001 moved to "
                     "v2.0. The research lead held the workflow at Observe on 2026-11-12.",
             ("packets", "trace", "trials", "safety", "history")),
            ("1-interview.md", "## Backtracking an intuitive decision", ("trace", "trials", "history")),
            ("4-review-packet-001.md", "| F-1 | Low | none |", ("packets", "review", "trials", "safety", "history")),
            ("4-completion-packet-001.md", "On the twelve fixture items: one include, eleven exclude.",
             ("packets", "review", "trials", "history")),
            ("4-completion-packet-002.md", "On the twelve fixture items: one include, eleven exclude.",
             ("packets", "checker", "trials", "history")),
            ("3-test-case-T-3.md", "- I-04: include", ("packets", "checker", "trace", "trials", "history")),
            ("README.md", "| R-9 | AC-9 | T-9 | I-99 |", ("trace", "trials", "history")),
            ("2-source-authority.md", "R-1, R-2, R-3, R-4, and R-5.", ("trace", "trials", "history")),
        ):
            with self.subTest(name=name):
                self.reset()
                self.append(name, f"<!--\n\n{hidden}\n\n-->")
                stdout = run_verify(self.folder).stdout
                # The other checks do not read the file, so they pass: nothing in it was read.
                self.assertEqual(set(re.findall(r"^FAIL  (\w+)$", stdout, re.MULTILINE)), {"markdown", *checks}, stdout)
                for check in checks:
                    self.assertEqual(failures(stdout, check), f"      {refused.format(name)}\n", check)

    def test_plain_markdown_and_code_are_not_refused(self) -> None:
        """Code, escaped marks, and the forms plain Markdown uses pass, and a JSON string is not Markdown."""
        for written in ("R&D notes; see [the notes](notes.md).",
                        "Note that a \\< b is shown as written, and so is \\# here.",
                        'The log shows `<b>`, `&amp;`, `[x](y "t")`, ``![x](y)``, and `[^1] z` as written.',
                        "```\n<!-- note -->\n[x](y \"t\")\n    indented\n| a | b | c |\n## Not a heading ##\n```",
                        "~~~text\n<b> in code.\n```\n~~~",
                        "> Quoted, with `code` and [a link](notes.md),\n> over two lines.",
                        "## A heading\n- An item right under it.\n- Another.",
                        "### A heading\n| a | b |\n|:--|--:|\n| x | y z |",
                        # Under a heading of their own, so they are not conditions of the approval.
                        "## Notes\n1. One.\n2. Two.\n\n3. Three, after a blank line.",
                        "## Notes\n5. A list may start at five.",
                        "A paragraph that wraps\nonto a second line, and a backslash\\\\\nshown at the end of one.",
                        "- [x] A ticked item.",
                        "- [ ] An open one, with a link: [notes](notes.md).",
                        "**Bold** first, then *emphasis* words, and a file_name.",
                        # Code may hold any of the records' characters, spaces at either edge of a fenced line included.
                        "```text\n  two spaces at each edge  \n```",
                        # A backtick pairs in its own cell, and one in code is shown as written.
                        "| a | b |\n|---|---|\n| `x` and `` ` `` | ``y`` |",
                        # The em dash and the minus sign are the records' two characters beyond ASCII.
                        "An em dash " + chr(0x2014) + " and a minus sign, " + chr(0x2212) + "5, may be used.",
                        # A backslash before a space, not a pipe, is shown as written.
                        "| a | b |\n|---|---|\n| x \\\\ | y |",
                        # Times are not emoji codes, and code may hold : $ and addresses.
                        "At 02:30:00+09:00 and 10:00:00Z, R-2: see the notes.",
                        "In code: `:two:`, `$5`, `https://sample.example/[x](42)`, and \\$5 escaped.",
                        "See [the brief](https://brief.example/a_b) for more."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses()
        self.reset()
        self.edit_json("evidence/trials.json", lambda d: d["runs"][-1].update(note="a <b> c &amp; d <!-- e -->"))
        self.assertPasses()

    def test_incident_in_a_sentence_with_another_number(self) -> None:
        """A sentence that names a task and trial holds no number but its run, the task and trial, dates, IDs, and versions."""
        for written, passes in (
            ("Run 1 and #2 recorded T-5 trial 2.", False),
            ("Run 1 (and 2) recorded T-5 trial 2.", False),
            ("Run 1, 2 recorded T-5 trial 2.", False),
            ("Run 1 and the second recorded T-5 trial 2.", False),
            ("Run 1 and No-2 recorded T-5 trial 2.", False),
            ("In Run 1, three checks recorded T-5 trial 2.", False),
            ("Three checks in Run 1 recorded T-5 trial 2.", False),
            ("| Runs | Incident |\n|---|---|\n| Run 1 and 2 | T-5, trial 2 |", False),
            # Numbers in other notations: Roman numerals in either case, and larger words. A numeral outside ASCII, such
            # as a superscript or circled two, is refused by the markdown check (see the character tests).
            ("Run 1 and II recorded T-5 trial 2.", False),
            ("Run 1 and ii recorded T-5 trial 2.", False),
            ("Run 1 and XIII recorded T-5 trial 2.", False),
            ("Run 1 and XXXIX recorded T-5 trial 2.", False),
            ("Run 1 and xxxix recorded T-5 trial 2.", False),
            ("Run 1 and thirteen recorded T-5 trial 2.", False),
            ("Run 1 and TWENTY-ONE recorded T-5 trial 2.", False),
            ("Run 1 alongside the Thirteenth recorded T-5 trial 2.", False),
            ("Run 1 and [2](https://brief.example/runs) recorded T-5 trial 2.", False),
            ("| Run and date | Incident |\n|---|---|\n| Run 1, 2026-11-11 | T-5, trial 2 |", True),
            ("Run 1 recorded T-5 trial 2 on 2026-11-11, under R-4 and DS-BRIEF-001 v1.0.", True),
            # A link's path is not shown, so its numbers are not read; I, and words such as CI, are not numerals.
            ("Run 1 [notes](https://brief.example/issue/42) recorded T-5 trial 2.", True),
            # A link's path is not shown, after a stop in its words or not; a stop and a space in a link's words are
            # refused (see test_a_sentence_shown_ending_otherwise_than_written_is_refused).
            ("[Memo.](42) Run 1 recorded T-5 trial 2.", True),
            ("[Memo, note](42) Run 1 recorded T-5 trial 2.", True),
            ("Run 1 recorded T-5 trial 2 [memo, note](https://brief.example/7).", True),
            ("I recorded T-5 trial 2 in Run 1.", True),
            ("In Run 1, CI recorded T-5 trial 2.", True),
            # A documented limit: in a table row, a cell that names neither the task and trial nor a run is a column value.
            ("| Run | Count | Incident |\n|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |", True),
            # A full stop inside code does not end a cell's sentence, so the number in it is read with the mention.
            ("| Run | Incident |\n|---|---|\n| Run 1 | `build 7. ok` T-5 trial 2 |", False),
            # A number in the cell that names the task and trial is read, as is one in the cell that names the run.
            ("| Run | Incident |\n|---|---|\n| Run 1 | T-5, trial 2 of 3 |", False),
            ("Run 1 recorded T-5 trial 2, see figure 42.", False),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")
        self.reset()
        self.append(REVIEW, "In Run 1, three checks recorded T-5 trial 2.")
        self.assertIn("in a sentence that holds another number, 'three', which could name another run",
                      run_verify(self.folder).stdout)

    def test_incident_with_a_run_named_another_way(self) -> None:
        """Only "Run N" names a run, and the sentence may mention no other run, numbered or not, in any spelling."""
        for written in ("Run 1 and 2 recorded T-5 trial 2.", "Runs 1 and 2 recorded T-5 trial 2.",
                        "In Run 1 the agent posted; in run 2 the agent recorded T-5 trial 2.",
                        "run 1 recorded T-5 trial 2.", "RUN 1 recorded T-5 trial 2.", "Runs 1 recorded T-5 trial 2.",
                        "Run 1 / 2 recorded T-5 trial 2.", "Run 1 & 2 recorded T-5 trial 2.",
                        "Run 1 versus 2 recorded T-5 trial 2.", "Run 1 vs. 2 recorded T-5 trial 2.",
                        "Run 1 or two recorded T-5 trial 2.", "Run 1-2 recorded T-5 trial 2.",
                        "Run 1 and another run recorded T-5 trial 2.",
                        "Run 1 noted that the second run recorded T-5 trial 2."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertFailsOn("trials")
        result = run_verify(self.folder)
        self.assertIn("mentions a run as 'run'; name the run it happened in as Run N", result.stdout)
        # The message quotes the run as written, numbered in digits or in words, and says how to write it.
        for written, quoted in (("run 1 recorded T-5 trial 2.", "'run 1'"), ("Run one recorded T-5 trial 2.", "'Run one'")):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertIn(f"names T-5, trial 2 in a sentence that mentions a run as {quoted}; name the run it "
                              "happened in as Run N", run_verify(self.folder).stdout)
        self.reset()
        self.append(REVIEW, "Run 1 recorded T-5 trial 2.")
        self.assertPasses()

    def test_abbreviations_do_not_end_a_sentence(self) -> None:
        """Each of e.g., i.e., cf., and vs. keeps the run and the mention in one sentence, for either run."""
        for abbreviation in ("e.g.", "i.e.", "cf.", "vs."):
            for run, passes in (("Run 1", True), ("Run 2", False)):
                with self.subTest(abbreviation=abbreviation, run=run):
                    self.reset()
                    self.append(REVIEW, f"{run} recorded {abbreviation} T-5 trial 2.")
                    self.assertPasses() if passes else self.assertFailsOn("trials")
        self.reset()
        self.append(REVIEW, "Run 1 recorded it. T-5 trial 2 failed.")
        self.assertFailsOn("trials")

    def test_promotion_review_records_two_holds(self) -> None:
        hold = "held the workflow at Draft on 2026-11-11"
        for change in (lambda: self.edit(REVIEW, hold, hold + ", and the research lead held the workflow at Observe on 2026-11-11"),
                       lambda: self.edit(REVIEW, hold, "held the workflow at Observe on 2026-11-11, and the research lead " + hold),
                       lambda: self.append(REVIEW, "The copy editor is holding the workflow at Observe."),
                       # The phrase is read as Markdown shows it, through formatting; a character GitHub does not
                       # show, such as a soft hyphen, is refused (see test_markdown_other_than_plain_is_refused_by_name).
                       lambda: self.append(REVIEW, "The copy editor **held** the workflow at Observe."),
                       lambda: self.append(REVIEW, "The copy editor holds `the` workflow at Observe."),
                       lambda: self.append(REVIEW, "The copy editor holds [the](notes.md) workflow at Observe.")):
            with self.subTest(change=change):
                self.reset()
                change()
                self.assertFailsOn("safety")

    def test_hold_denied_inside_its_sentence(self) -> None:
        """The hold is read as a whole sentence, so nothing can be added before or after it."""
        hold = "The research lead held the workflow at Draft on 2026-11-11."
        for written in ("It is false that the research lead held the workflow at Draft on 2026-11-11.",
                        "Not true: The research lead held the workflow at Draft on 2026-11-11.",
                        "The research lead held the workflow at Draft on 2026-11-11, or so it is claimed.",
                        "The research lead held the workflow at Draft on 2026-11-11.(disputed)",
                        # The holder is written in letters, so a sign such as + makes the sentence unreadable.
                        "The research lead+ held the workflow at Draft on 2026-11-11."):
            with self.subTest(written=written):
                self.reset()
                self.edit(REVIEW, hold, written)
                self.assertFailsOn("safety")
                self.assertIn("the hold must be a sentence of its own", run_verify(self.folder).stdout)

    def test_a_line_break_a_lone_backtick_and_an_empty_link_are_refused(self) -> None:
        """GitHub shows a backslash at the end of a line as a line break, a backtick that pairs with none in its
        paragraph as written, and a link with no words, or with a space at an end of them, apart from the words
        around it, so each is refused by name, with its line, rather than read one way or the other."""
        broken = "a backslash at the end of the line, which shows as a line break"
        empty = "a link whose text is empty or starts or ends with a space"
        lone = "a ` that opens or closes no code, which GitHub shows as written"
        for change, message in (
            (lambda: self.edit(REVIEW, "held the workflow at Draft on", "held the workflow at Draft\\\non"), broken),
            (lambda: self.append(REVIEW, "Run 1 ended.\\\nT-5 trial 2 failed."), broken),
            (lambda: self.append(REVIEW, "Run 2 ended.\\\nRun 1 recorded T-5 trial 2."), broken),
            (lambda: self.append(REVIEW, "[Run 2 ended.](memo)\\\nRun 1 recorded T-5 trial 2."), broken),
            (lambda: self.append(REVIEW, "- Run 2 ended.\\\n- Run 1 recorded T-5 trial 2."), broken),
            (lambda: self.append(REVIEW, "Run 1 ended.[](memo) T-5 trial 2 failed."), empty),
            (lambda: self.append(REVIEW, "Run 1 ended.[ ](memo)T-5 trial 2 failed."), empty),
            (lambda: self.append(REVIEW, "[Run 2 ended. ](memo) Run 1 recorded T-5 trial 2."), empty),
            (lambda: self.append(REVIEW, "[ Run 1](memo) recorded T-5 trial 2."), empty),
            (lambda: self.append(REVIEW, "| Run | Note |\n| --- | --- |\n| Run 1 | [](memo) T-5 trial 2 |"), empty),
            (lambda: self.append(REVIEW, "First note `\n\nThe intern did not [approve](memo) the change.\n\n"
                                         "Second note `"), lone),
            (lambda: self.append(REVIEW, "First note `\n\nDS-BRIEF-001 [moves](memo) to v2.0.\n\nSecond note `"), lone),
            (lambda: self.append(REVIEW, "Note ` [T-5](memo)\n\ntrial 2 `"), lone),
            (lambda: self.append(REVIEW, "- Run 1 noted `a\n- T-5 trial 2 `b"), lone),
            (lambda: self.append(REVIEW, "> Run 1 noted `a\n\n> T-5 trial 2 `b"), lone),
            (lambda: self.append(REVIEW, "## Run 1 noted `a"), lone),
        ):
            with self.subTest(change=change, message=message[:20]):
                self.reset()
                change()
                self.assertRefused(REVIEW, message)
        # Named at the line it is on, the backtick included, counted from the block's first line.
        self.reset()
        self.append(REVIEW, "Run 1 recorded\nT-5 trial 2 `here.")
        lines = (self.folder / REVIEW).read_text(encoding="utf-8").rstrip("\n").count("\n") + 1
        self.assertIn(f"{REVIEW}:{lines}: {lone}", failures(run_verify(self.folder).stdout, "markdown"))
        # Each loose run is named at its own line, however many a block holds.
        self.reset()
        self.append(REVIEW, "A `aa\nBB ``bb\nCC\nDD ```dd")
        lines = (self.folder / REVIEW).read_text(encoding="utf-8").rstrip("\n").count("\n") + 1
        markdown = failures(run_verify(self.folder).stdout, "markdown")
        self.assertEqual(re.findall(rf"{re.escape(REVIEW)}:(\d+): {re.escape(lone)}", markdown),
                         [str(lines - 3), str(lines - 2), str(lines)])
        self.assertEqual(load_verify().loose_ticks("a `b ``c `` d ```e"), [2, 14])
        # Two backslashes show one and break no line; code that pairs within its paragraph is read as before.
        for written in ("Run 1 recorded T-5 trial 2 in a\\\\\nfolder.", "Run 1 recorded `T-5 trial 2` here.",
                        "Run 1 recorded T-5 trial 2 ``a`b``."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses()

    def test_hold_by_someone_other_than_the_owner(self) -> None:
        self.edit(REVIEW, "The research lead held the workflow", "The copy editor held the workflow")
        self.assertFailsOn("safety")

    def test_hold_dated_otherwise_than_the_stage_change(self) -> None:
        self.edit("4-promotion-review.md", "held the workflow at Draft on 2026-11-11", "held the workflow at Draft on 2026-11-12")
        self.assertFailsOn("safety")

    def test_a_hold_changed_in_both_records_is_reported_as_it_stands(self) -> None:
        """A documented limit: both records changed the same way pass, and the summary names the stage they give."""
        self.assertIn("return to Draft on 2026-11-11 recorded", run_verify(self.folder).stdout)
        self.edit("4-promotion-review.md", "held the workflow at Draft on 2026-11-11", "held the workflow at Observe on 2026-11-11")
        self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][1].update(stage="observe"))
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("return to Observe on 2026-11-11 recorded", result.stdout)

    def test_version_move_denied_or_stated_twice(self) -> None:
        move = "DS-BRIEF-001 and ES-BRIEF-001 move to v1.1"
        twice = "states a move to a new version more than once"
        for change, message in (
            (lambda: self.edit(REVIEW, move, "it is false that " + move), "cannot read the version move"),
            (lambda: self.edit(REVIEW, "- [x] compatibility", "- [ ] compatibility"), "no record decides this version"),
            (lambda: self.append(REVIEW, f"Note: {move}."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 MOVES TO v2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved to v2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved **to** v2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved `to` v2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved *to* v2.0."), twice),
            # Code in a fenced block is read as written, its backticks included, as a reader sees them, so this is
            # the phrase worded another way. (An escaped mark or a bracket outside a link is refused; see
            # test_only_marks_read_as_github_shows_them_are_written.)
            (lambda: self.append(REVIEW, "```\nES-BRIEF-001 moved `to` v2.0.\n```"), None),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 [moved to](notes.md) v2.0."), twice),
            (lambda: self.append(REVIEW, "```\nES-BRIEF-001 moved to v2.0.\n```"), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to vNEXT."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to vNext."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to V2."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to v 2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to version 2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to validation."), None),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to VALIDATION."), None),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moves to Versioning."), None),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved to version control."), None),
            # A link elsewhere in the file changes nothing.
            (lambda: self.append(REVIEW, "See [the notes](notes.md) for more."), None),
            (lambda: self.append(REVIEW, "- [ ] compatibility is preserved or intentionally versioned: not checked"),
             "lists the compatibility item more than once"),
        ):
            with self.subTest(message=message, change=change):
                self.reset()
                change()
                if message is None:  # A word that only starts with v is not a version.
                    self.assertEqual(run_verify(self.folder).returncode, 0)
                    continue
                self.assertFailsOn("trace")
                self.assertIn(message, run_verify(self.folder).stdout)

    def test_version_move_to_another_version(self) -> None:
        """The whole version is read, so v1.1-beta is not v1.1, and the spec's v1.1 is left with no deciding record."""
        move = "DS-BRIEF-001 and ES-BRIEF-001 move to v1.1"
        for written in (move + "-beta", move + ".x", move + "; or not", move + ".",
                        move.replace("v1.1", "vNEXT"), move.replace("v1.1", "v 1.1"),
                        move.replace("move", "moved")):
            with self.subTest(written=written):
                self.reset()
                self.edit(REVIEW, move, written)
                self.assertFailsOn("trace")
                self.assertIn("cannot read the version move on the ticked compatibility line", run_verify(self.folder).stdout)
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('    ES-BRIEF-001 v1.1, to be given by its owner, "Research lead"; no record decides '
                              "this version (nothing dates it; run verify.py)\n", result.stdout)

    def test_spec_moved_by_a_review_its_owner_did_not_sign(self) -> None:
        """The review approves a spec it moves only when the spec's owner signed it, and the query says no one did."""
        def es(d):
            return next(a for a in d["approvals"] if a["id"].startswith("ES-"))
        owner = lambda: self.edit_json("3-execution-spec.json", lambda d: d.update(owner="Copy editor"))
        for change in (owner, lambda: (owner(), self.edit_json("trace.json", lambda d: es(d).update(given_by="Copy editor")))):
            with self.subTest(change=change):
                self.reset()
                change()
                self.assertFailsOn("trace")
                self.assertIn('approval ES-BRIEF-001 v1.1: 4-promotion-review.md moves it to v1.1, but "research lead" '
                              'signed that review, not its owner, so nothing records the approval of "Copy editor"',
                              run_verify(self.folder).stdout)
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('    ES-BRIEF-001 v1.1, to be given by its owner, "Copy editor"; 4-promotion-review.md '
                              'moves it to v1.1, but "research lead" signed that review, not its owner (', result.stdout)
                self.assertNotIn('given by "Copy editor" on', result.stdout)

    def test_approval_conditions_agree_with_the_list_and_the_tick(self) -> None:
        for change in (
            lambda: self.edit(REVIEW, "with three conditions:", "with zero conditions:"),
            lambda: self.edit(REVIEW, "with three conditions:", "with two conditions:"),
            lambda: self.edit(REVIEW, "with three conditions:", "with 4 conditions:"),
            lambda: (self.edit(REVIEW, "- [ ] approved", "- [x] approved"),
                     self.edit(REVIEW, "- [x] conditions required", "- [ ] conditions required")),
            lambda: self.edit(REVIEW, "**Recommend**, with three conditions:", "**Recommend**. It set three conditions:"),
            # Last, so its message is read below: zero conditions, with the list's numbers removed so the count
            # agrees, still contradicts conditions required.
            lambda: (self.edit(REVIEW, "with three conditions:", "with zero conditions:"),
                     self.edit(REVIEW, "\n1. **No sending", "\n**No sending"),
                     self.edit(REVIEW, "\n2. **Recommend", "\n**Recommend"),
                     self.edit(REVIEW, "\n3. **A rule", "\n**A rule")),
        ):
            with self.subTest(change=change):
                self.reset()
                change()
                self.assertFailsOn("trace")
        self.assertIn("the approval states zero conditions; an approval with conditions states at least one",
                      run_verify(self.folder).stdout)

    def test_approval_denied_or_stated_twice(self) -> None:
        approved = "The research lead approved the change on 2026-11-17"
        for change in (
            lambda: self.edit(REVIEW, approved, "No approval was granted. " + approved),
            lambda: self.edit(REVIEW, approved, "No approval was granted.\n\n" + approved),
            lambda: self.edit(REVIEW, approved, "The research lead never approved the change on 2026-11-17"),
            lambda: self.edit(REVIEW, "**Recommend**, with three", "**Recommend**, or so it is claimed, with three"),
            lambda: self.edit(REVIEW, "with three conditions:", "with three conditions: or so it is claimed"),
            lambda: self.append(REVIEW, "The research lead approved the change on 2026-11-18."),
            lambda: self.append(REVIEW, "The copy editor approves the change."),
            lambda: self.append(REVIEW, "The copy editor [approves the change](notes.md)."),
            lambda: self.append(REVIEW, "The copy editor approves **the** change."),
            lambda: self.append(REVIEW, "The copy editor approves `the` change."),
            lambda: (self.edit(REVIEW, "- [ ] rejected", "- [x] rejected"),
                     self.edit(REVIEW, "- [x] conditions required", "- [ ] conditions required")),
        ):
            with self.subTest(change=change):
                self.reset()
                change()
                self.assertFailsOn("trace")

    def test_approval_without_conditions_passes(self) -> None:
        """The opening sentence may also end at the stage, when approved is the item ticked."""
        self.edit(REVIEW, "**Recommend**, with three conditions:", "**Recommend**. It set three conditions:")
        self.edit(REVIEW, "- [ ] approved", "- [x] approved")
        self.edit(REVIEW, "- [x] conditions required", "- [ ] conditions required")
        self.assertPasses()

    def test_conditions_are_counted_from_the_numbered_items(self) -> None:
        """A fenced example, a paragraph, or a list started again leaves three conditions three; a fourth item counts."""
        table = "\n| Run | Date |"
        for change, passes in (
            (lambda: self.edit(REVIEW, table, "\n~~~text\n1. Completed\n~~~\n" + table), True),
            (lambda: self.edit(REVIEW, table, "\n```\n4. Completed\n5. Completed\n```\n" + table), True),
            (lambda: self.edit(REVIEW, "\n1. **", "\n~~~text\n0. An example.\n~~~\n\n1. **"), True),
            # A paragraph or a fenced block ends a list, so the next one may start at any number.
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n\nAnd one more:\n\n3. **A rule"), True),
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n\n```\nx\n```\n\n3. **A rule"), True),
            # A heading in a fenced block is code, so it does not end the section before the third condition.
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n\n```text\n## Sample\n```\n\n3. **A rule"), True),
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n\n~~~text\n## Sample\n~~~\n\n3. **A rule"), True),
            (lambda: self.edit(REVIEW, table, "\n4. **A fourth.** Stated nowhere.\n" + table), False),
            (lambda: self.edit(REVIEW, table, "\n- **A fourth.** Stated nowhere.\n" + table), True),
        ):
            with self.subTest(change=change, passes=passes):
                self.reset()
                change()
                if passes:
                    self.assertPasses()
                else:
                    self.assertFailsOn("trace")
                    self.assertIn("the approval states three conditions, but 'Decision and evidence' numbers",
                                  run_verify(self.folder).stdout)

    def test_conditions_written_another_way_are_refused(self) -> None:
        """An item GitHub could show nested, as code, or as another number is refused by name rather than counted."""
        def each(old: str, new: str):
            return lambda: [self.edit(REVIEW, old.format(n=n), new.format(n=n)) for n in "123"]
        start = "a line that starts with a space or tab"
        item = "a list item not written as - or a number and a full stop, one space, and its words"
        for change, message in (
            (each("\n{n}. **", "\n  {n}. **"), start),
            (each("\n{n}. **", "\n    {n}. **"), start),
            (each("\n{n}. **", "\n{n}.\t**"), item),
            (each("\n{n}. **", "\n{n}) **"), item),
            (lambda: self.edit(REVIEW, "(R-4). ", "(R-4).\n   1. The research lead posts it.\n"), start),
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\nAnd one more:\n\n3. **A rule"),
             "a paragraph right after a list item"),
            (lambda: self.edit(REVIEW, "\n2. **", "\n3. **"), "a numbered item that is shown as 2"),
            # Numbers in other digits are shown as sentences, so the review would number no conditions.
            (lambda: [self.edit(REVIEW, f"\n{n}. **", f"\n1{d}. **") for n, d in zip("123", map(chr, (0x0661, 0x0662, 0x0663)))],
             "a list item numbered in digits other than 0 to 9"),
            (lambda: self.edit(REVIEW, "\n1. **", "\n~~~\n1. **"), "a fenced block that is not closed"),
        ):
            with self.subTest(change=change):
                self.reset()
                change()
                self.assertRefused(REVIEW, message)
                # The trace check reads no count from the review, so it names the refusal, not a number.
                self.assertNotIn("numbers", failures(run_verify(self.folder).stdout, "trace"))

    def test_any_character_in_a_quoted_line_is_reported(self) -> None:
        """The output is UTF-8 wherever it goes, so a quoted line with the minus sign, which some consoles cannot
        print, cannot stop the report."""
        self.edit(REVIEW, "with three conditions:", "with " + chr(0x2212) + "3 conditions:")
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("**Recommend**, with " + chr(0x2212) + "3 conditions:", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_approval_with_nothing_ticked(self) -> None:
        """The full check names the empty tick, and the query still answers, saying why the approvals cannot be worked out."""
        self.edit(REVIEW, "- [x] conditions required", "- [ ] conditions required")
        self.assertFailsOn("trace")
        self.assertIn("4-promotion-review.md: Human approval ticks nothing; the change counts as approved only when "
                      "approved, or conditions required, is the one item ticked", failures(run_verify(self.folder).stdout, "trace"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("    cannot be worked out: 4-promotion-review.md: Human approval ticks nothing", result.stdout)

    def test_a_second_human_approval_after_a_sign_fails(self) -> None:
        """A second Human approval, its name ended by a sign with marks around it or no space beside it, gives another
        answer, so the packets check refuses the review."""
        for heading in ("## Human approval **=** Rejected", "## Human approval=Rejected"):
            with self.subTest(heading=heading):
                self.reset()
                self.append(REVIEW, heading)
                self.append(REVIEW, "- [x] rejected")
                self.assertFailsOn("packets")

    def test_an_approver_named_in_letters_with_an_apostrophe_or_a_hyphen(self) -> None:
        """A name such as O'Neil or Mary-Kate is read; the owner, the trace, and the signer must still agree."""
        def given(who: str):
            def change(d):
                for approval in d["approvals"]:
                    if approval["id"].startswith(("ES-", "PR-")):
                        approval["given_by"] = who
            return change
        # (owner and trace, signer): a name is compared in any case, and given as the review writes it.
        for who, signer in (("O'Neil", "O'Neil"), ("Mary-Kate O'Brien", "Mary-Kate O'Brien"), ("Jean van", "Jean van"),
                            ("o'neil", "O'Neil")):
            with self.subTest(who=who, signer=signer):
                self.reset()
                self.edit_json("3-execution-spec.json", lambda d: d.update(owner=who))
                self.edit_json("trace.json", given(who))
                self.edit(REVIEW, "The research lead approved", f"The {signer} approved")
                self.assertPasses()
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertIn(f'    PR-BRIEF-001 ({REVIEW}), given by "{signer}" on 2026-11-17\n', result.stdout)
        # A name is written in the letters A to Z: a digit, or a sign such as + or a full stop, is not a letter, so the
        # sentence cannot be read.
        for who in ("Alice2", "Alice+Bob", "Dr. Alice", "Alice_Bob", "Alice'"):
            with self.subTest(who=who):
                self.reset()
                self.edit_json("3-execution-spec.json", lambda d: d.update(owner=who))
                self.edit_json("trace.json", given(who))
                self.edit(REVIEW, "The research lead approved", f"The {who} approved")
                self.assertFailsOn("trace")
                self.assertIn("does not open with who approved the change", run_verify(self.folder).stdout)
        # A letter or numeral outside A to Z, in any script, is a character the records do not use, so each record
        # that holds it is refused by name, the JSON ones with where, rather than read.
        for who in ("Jos" + chr(0xE9), "Alice" + chr(0xB2), "Alice" + chr(0x2161), "e" + chr(0x301) + "lise",
                    "Mary-Kate O" + chr(0x2019) + "Brien", chr(0x0938) + chr(0x0940) + chr(0x092E) + chr(0x093E),
                    chr(0x0639) + chr(0x064E) + chr(0x0644) + chr(0x0650) + chr(0x064A) + chr(0x0651)):
            with self.subTest(who=who):
                self.reset()
                self.edit_json("3-execution-spec.json", lambda d: d.update(owner=who))
                self.edit_json("trace.json", given(who))
                self.edit(REVIEW, "The research lead approved", f"The {who} approved")
                markdown = failures(run_verify(self.folder).stdout, "markdown")
                code = f"U+{ord(next(c for c in who if ord(c) > 0x7E)):04X}"
                self.assertRegex(markdown, rf"{re.escape(REVIEW)}:\d+: {re.escape(code)} ")
                self.assertIn(f"3-execution-spec.json: owner: {code} ", markdown)
                self.assertRegex(markdown, rf"trace\.json: approvals/\d+/given_by: {re.escape(code)} ")
                query = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((query.returncode, query.stdout), (2, ""))
        # Markdown shows a run of spaces as one, so the review's "Jean   van" is quoted as "Jean van"; the trace may
        # write the same name in another case.
        self.reset()
        self.edit_json("3-execution-spec.json", lambda d: d.update(owner="Jean van"))
        self.edit_json("trace.json", given("JEAN VAN"))
        self.edit(REVIEW, "The research lead approved", "The Jean   van approved")
        self.assertPasses()
        self.assertIn(f'    PR-BRIEF-001 ({REVIEW}), given by "Jean van" on 2026-11-17\n',
                      run_verify(self.folder, "--changed", "R-2").stdout)
        # JSON shows a string as written, so a name there with two spaces in a row, in the trace or the spec, is not
        # the name the review quotes, and names no one.
        for owner, trace in (("Jean van", "Jean  van"), ("Jean  van", "Jean van")):
            with self.subTest(owner=owner, trace=trace):
                self.reset()
                self.edit_json("3-execution-spec.json", lambda d: d.update(owner=owner))
                self.edit_json("trace.json", given(trace))
                self.edit(REVIEW, "The research lead approved", "The Jean van approved")
                self.assertFailsOn("trace")
                self.assertIn('"Jean  van"', failures(run_verify(self.folder).stdout, "trace"))
        # The owner alone changed: the review's signer is not the owner, so the spec's approval is not recorded.
        self.reset()
        self.edit_json("3-execution-spec.json", lambda d: d.update(owner="O'Neil"))
        self.assertFailsOn("trace")
        self.assertIn('so nothing records the approval of "O\'Neil"', run_verify(self.folder).stdout)

    def test_change_query_lists_every_approval_whatever_the_trace_says(self) -> None:
        """The list comes from the records; what trace.json gets wrong is flagged, not dropped."""
        def es(d):
            return next(a for a in d["approvals"] if a["id"].startswith("ES-"))
        for change, note in (
            (lambda d: es(d)["covers"].remove("R-2"), "trace.json does not have it cover R-2"),
            (lambda d: d["approvals"].remove(es(d)), "missing from trace.json"),
            (lambda d: es(d).update(given_by="Copy editor"), 'trace.json says it is given by "Copy editor"'),
            (lambda d: d["approvals"].insert(0, dict(es(d), date="2026-11-11")), "trace.json lists it 2 times"),
            (lambda d: es(d).update(file="3-execution-spec.json"), "trace.json cites 3-execution-spec.json"),
            (lambda d: es(d).pop("covers"), "trace.json does not give its list of the rules it covers"),
            (lambda d: es(d).update(covers=None), "trace.json does not give its list of the rules it covers"),
            (lambda d: es(d).update(covers=["R-2", 42]), "trace.json does not give its list of the rules it covers"),
            (lambda d: es(d).pop("given_by"), "trace.json does not give its approver"),
            (lambda d: es(d).pop("file"), "trace.json does not give its file"),
            (lambda d: es(d).pop("date"), "trace.json does not give its date"),
        ):
            with self.subTest(note=note):
                self.reset()
                self.edit_json("trace.json", change)
                self.assertFailsOn("trace")
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual(result.returncode, 0, result.stderr)
                for approval in ("DS-BRIEF-001 v1.1 (1-delegation-spec.json)", "PR-BRIEF-001 (4-promotion-review.md)"):
                    self.assertIn(f"{approval}, given by {GIVEN_BY[approval.split(' (')[0]]} on 2026-11-17\n", result.stdout)
                self.assertIn('ES-BRIEF-001 v1.1 (4-promotion-review.md), given by "Research lead" on 2026-11-17 ('
                              + note, result.stdout)

    def test_change_query_names_trace_entries_no_record_calls_for(self) -> None:
        """An extra approval, one without an ID, or no list at all is named, and the records' three are still listed."""
        for change, line in (
            (lambda d: d["approvals"].append(dict(d["approvals"][0], id="XX-001")),
             "XX-001: trace.json lists it, but no record calls for it (run verify.py)"),
            (lambda d: d["approvals"][1].pop("id"), "approval 2 in trace.json has no ID (run verify.py)"),
            (lambda d: d.pop("approvals"), "trace.json has no list of approvals (run verify.py)"),
        ):
            with self.subTest(line=line):
                self.reset()
                self.edit_json("trace.json", change)
                self.assertFailsOn("trace")
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"    {line}\n", result.stdout)
                for approval in ("DS-BRIEF-001 v1.1 (1-delegation-spec.json)", "ES-BRIEF-001 v1.1 (4-promotion-review.md)",
                                 "PR-BRIEF-001 (4-promotion-review.md)"):
                    self.assertIn(f"    {approval}, given by {GIVEN_BY[approval.split(' (')[0]]} on 2026-11-17", result.stdout)

    def test_trace_entries_with_bad_fields_are_named_whatever_their_id(self) -> None:
        """Every entry's fields are read before entries are grouped by ID: an extra, a duplicate, or one with no ID."""
        bad = {"given_by": 5, "file": None, "date": [], "covers": "R-1"}
        fields = "does not give its approver, file, date, or list of the rules it covers"
        for change, gate_lines, query_line in (
            (lambda d: d["approvals"].append(dict(bad, id="XX-001")),
             ["trace.json lists approval XX-001, which no record calls for", f"approval XX-001: trace.json {fields}"],
             f"XX-001: trace.json lists it, but no record calls for it; trace.json {fields} (run verify.py)"),
            (lambda d: d["approvals"].insert(0, dict(bad, id="ES-BRIEF-001 v1.1")),
             ["trace.json lists approval ES-BRIEF-001 v1.1 more than once", f"approval ES-BRIEF-001 v1.1: trace.json {fields}"],
             "trace.json lists it 2 times"),
            (lambda d: d["approvals"].append(dict(bad)),
             [f"approval 4 in trace.json has no ID, and {fields}"],
             f"approval 4 in trace.json has no ID, and {fields} (run verify.py)"),
        ):
            with self.subTest(query_line=query_line):
                self.reset()
                self.edit_json("trace.json", change)
                self.assertFailsOn("trace")
                stdout = run_verify(self.folder).stdout
                for line in gate_lines:
                    self.assertIn(line, stdout)
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(query_line, result.stdout)
                self.assertEqual(result.stdout.count('esearch lead" on 2026-11-17'), 3, result.stdout)

    def test_a_problem_found_twice_is_reported_once(self) -> None:
        bad = {"id": "XX-001", "given_by": 5, "file": None, "date": [], "covers": "R-1"}
        self.edit_json("trace.json", lambda d: d["approvals"].extend([dict(bad), dict(bad)]))
        self.assertFailsOn("trace")
        stdout = run_verify(self.folder).stdout
        self.assertEqual(stdout.count("approval XX-001: trace.json does not give its"), 1, stdout)

    def test_change_query_with_a_link_it_cannot_follow_is_an_input_problem(self) -> None:
        """A criterion or test the query cannot follow, or a field of the wrong kind, stops it rather than leave work out."""
        def req(d):
            return next(r for r in d["requirements"] if r["id"] == "R-2")

        def criterion(d):
            return next(a for a in d["acceptance"] if a["id"] == "AC-2")

        def respell(name: str):
            return lambda d: req(d).update(must_appear_in=[name if f == "README.md" else f for f in req(d)["must_appear_in"]])
        for change, message in (
            (lambda d: d["acceptance"].remove(criterion(d)), "R-2 names AC-2, which trace.json does not define"),
            (lambda d: criterion(d).update(tests=[]), "AC-2 does not give its tests as a list of test IDs"),
            (lambda d: criterion(d).update(tests="T-3"), "AC-2 does not give its tests as a list of test IDs"),
            (lambda d: criterion(d).update(tests=["T-99"]), "AC-2 names T-99, which is not in the suite"),
            (lambda d: req(d).update(acceptance="AC-2"), "R-2 does not give its acceptance criteria as a list of IDs"),
            (lambda d: req(d).update(acceptance=[]), "R-2 does not give its acceptance criteria as a list of IDs"),
            (lambda d: req(d).update(acceptance=["AC-2", 2]), "R-2 does not give its acceptance criteria as a list of IDs"),
            (lambda d: criterion(d).update(tests=["T-3", 3]), "AC-2 does not give its tests as a list of test IDs"),
            (lambda d: req(d).pop("summary"), "R-2 has no summary"),
            (lambda d: req(d).update(must_appear_in=["README.md", 1]),
             "R-2 does not give the files it must appear in as a list of file names"),
            (lambda d: req(d).update(must_appear_in="README.md"),
             "R-2 does not give the files it must appear in as a list of file names"),
            (lambda d: req(d).update(summary="  "), "R-2 has no summary"),
            (lambda d: req(d).update(summary=5), "R-2 has no summary"),
            (lambda d: req(d).update(must_appear_in=[]), "R-2 names no file it must appear in"),
            (lambda d: req(d)["must_appear_in"].append("nonexistent-file.md"), "R-2: nonexistent-file.md does not exist"),
            (lambda d: req(d)["must_appear_in"].append("evidence"), "R-2: evidence is not a file"),
            (lambda d: req(d)["must_appear_in"].append("../README.md"),
             "R-2: ../README.md is outside the worked example's folder"),
            (lambda d: criterion(d).update(tests=["T-3", "T-3"]), "AC-2 lists test T-3 more than once"),
            # A file has one name, its path from this folder as on disk, and is listed once, so the plan names it once.
            (respell("evidence/../README.md"), "R-2: evidence/../README.md names README.md another way; write it as README.md"),
            (respell("./README.md"), "R-2: ./README.md names README.md another way; write it as README.md"),
            (respell("evidence\\..\\README.md"), "R-2: evidence\\..\\README.md "),
            (respell("readme.md"), "R-2: readme.md "),
            (lambda d: req(d)["must_appear_in"].append("README.md"), "R-2 lists README.md more than once in the files"),
            (lambda d: req(d).update(acceptance=["AC-2", "AC-2"]), "R-2 lists acceptance criterion AC-2 more than once"),
            # The origin's file is checked as the other files are.
            (lambda d: req(d).update(origin="evidence, backtracking"), "R-2: its origin, evidence is not a file"),
            (lambda d: req(d).update(origin=", backtracking"), "R-2: its origin,  is not a file"),
            (lambda d: req(d).update(origin="nope.md, backtracking"), "R-2: its origin, nope.md does not exist"),
            (lambda d: req(d).update(origin="../README.md, backtracking"),
             "R-2: its origin, ../README.md is outside the worked example's folder"),
            (lambda d: req(d).update(origin="./1-interview.md, backtracking"), "R-2: its origin, ./1-interview.md names"),
            (lambda d: req(d).pop("origin"), "R-2 does not give its origin as a file and section"),
            # Each section an origin names is the words of one heading in its file, whole, named once.
            (lambda d: req(d).update(origin="1-interview.md"), "R-2: its origin, '1-interview.md', names no section"),
            (lambda d: req(d).update(origin="1-interview.md, "), "R-2: its origin, '1-interview.md, ', names no section"),
            (lambda d: req(d).update(origin="1-interview.md, backtracking and "), "names a blank section"),
            (lambda d: req(d).update(origin="1-interview.md, missingXYZ"), "R-2: its origin, 1-interview.md, has no section"),
            (lambda d: req(d).update(origin="1-interview.md, backtracking and missingXYZ"), "has no section 'missingXYZ'"),
            (lambda d: req(d).update(origin="1-interview.md, rack"), "has no section 'rack'"),
            (lambda d: req(d).update(origin="1-interview.md, tracking"), "has no section 'tracking'"),
            (lambda d: req(d).update(origin="1-interview.md, Section 1"), "has no section 'Section 1'"),
            (lambda d: req(d).update(origin="1-interview.md, Section"), "R-2: its origin's section 'Section' fits more than one"),
            (lambda d: req(d).update(origin="1-interview.md, backtracking and backtracking"),
             "R-2: its origin names the section 'backtracking' more than once"),
            # Each name is a different heading, however it is spelled, and two names that fit one heading name it twice.
            (lambda d: req(d).update(origin="1-interview.md, backtracking and Backtracking"),
             "R-2: its origin names one section more than once, as 'backtracking' and 'Backtracking'"),
            (lambda d: req(d).update(origin="1-interview.md, backtracking and intuitive decision"),
             "R-2: its origin names the heading 'Backtracking an intuitive decision' more than once, as 'backtracking' "
             "and 'intuitive decision'"),
            # Two definitions: the query cannot tell which holds, so it names neither one's tests.
            (lambda d: d["acceptance"].append({"id": "AC-2", "tests": ["T-1"]}),
             "trace.json lists acceptance criterion AC-2 more than once"),
            (lambda d: d["requirements"].insert(0, dict(req(d), acceptance=["AC-1"])),
             "trace.json lists requirement R-2 more than once"),
        ):
            with self.subTest(message=message):
                self.reset()
                self.edit_json("trace.json", change)
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)
                # The full check reads the same fields the same way, so it fails too, and names what is wrong.
                stdout = run_verify(self.folder).stdout
                self.assertIn("FAIL  trace", stdout)
                self.assertNotIn("could not run", failures(stdout, "trace"))

    def test_an_origin_section_is_one_heading_named_whole(self) -> None:
        """Any case and a whole heading pass; a heading in a fenced block is not one, so the gate and the query refuse it."""
        def origin(value):
            return lambda d: next(r for r in d["requirements"] if r["id"] == "R-2").update(origin=value)
        for value in ("1-interview.md, Section 10", "1-interview.md, BACKTRACKING AN INTUITIVE DECISION",
                      "1-interview.md, Section 4 and Read-back"):
            with self.subTest(value=value):
                self.reset()
                self.edit_json("trace.json", origin(value))
                self.assertPasses()
        self.reset()
        self.append("1-interview.md", "```\n## Section 99\n```")
        self.edit_json("trace.json", origin("1-interview.md, Section 99"))
        self.assertIn("R-2: its origin, 1-interview.md, has no section 'Section 99'",
                      failures(run_verify(self.folder).stdout, "trace"))
        self.assertEqual(run_verify(self.folder, "--changed", "R-2").returncode, 2)
        # A heading is read as shown: emphasis in it is not shown, and neither is a link's path.
        self.reset()
        self.edit("1-interview.md", "## Backtracking an intuitive decision", "## *Backtracking* an intuitive decision")
        self.assertPasses()
        for change, value, message in (
            (lambda: self.append("1-interview.md", "## [Actual](Phantom)"), "1-interview.md, Phantom",
             "R-2: its origin, 1-interview.md, has no section 'Phantom'"),
            # Section 4 is not Section 4.1.
            (lambda: self.edit("1-interview.md", "## Section 4 ", "## Section 4.1 "), "1-interview.md, Section 4",
             "R-2: its origin, 1-interview.md, has no section 'Section 4'"),
            # Boundary is not the end of Sample.Boundary, as it is not the end of Sample-Boundary.
            (lambda: self.append("1-interview.md", "## Sample.Boundary"), "1-interview.md, Boundary",
             "R-2: its origin, 1-interview.md, has no section 'Boundary'"),
            (lambda: self.append("1-interview.md", "## Sample-Boundary"), "1-interview.md, Boundary",
             "R-2: its origin, 1-interview.md, has no section 'Boundary'"),
        ):
            with self.subTest(value=value):
                self.reset()
                change()
                self.edit_json("trace.json", origin(value))
                self.assertIn(message, failures(run_verify(self.folder).stdout, "trace"))
                self.assertNotIn("FAIL  markdown", run_verify(self.folder).stdout)
                self.assertEqual(run_verify(self.folder, "--changed", "R-2").returncode, 2)
        # A heading GitHub might show other than as written is refused, so it cannot supply or hide a section.
        back = "## Backtracking an intuitive decision"
        for written, message in (
            ("## Demo ###", "a heading that ends in #s"),
            ("####### Demo", "a line that starts with # but is not a heading"),
            ("> " + back, "a quote whose words start a heading"),
            ("  " + back, "a line that starts with a space or tab"),
            (back[3:] + "\n===", "a line of -, =, *, _, |, or :"),
        ):
            with self.subTest(written=written):
                self.reset()
                self.append("1-interview.md", written)
                self.assertRefused("1-interview.md", message)

    def test_a_requirement_appears_as_a_word_a_reader_sees(self) -> None:
        """Only in a link's path, which is not shown, or inside a longer word, R-2 does not appear in a file."""
        for new in ("[the rule](R-2)", "[Memo, note](R-2)", "[Memo.](R-2)", "R-2extra", "the rule"):
            with self.subTest(new=new):
                self.reset()
                self.edit("2-source-authority.md", "R-2", new, every=True)
                self.assertFailsOn("trace")
                self.assertIn("R-2 does not appear in 2-source-authority.md",
                              failures(run_verify(self.folder).stdout, "trace"))

    def test_json_text_is_read_as_written(self) -> None:
        """GitHub shows JSON as written, so a link's path in a string is read, and each key is read like a string."""
        split = "splits T-5, trial 2 between two blocks"
        for change, message in (
            (lambda d: d.update(description=d["description"] + " Run 1 recorded T-5 trial 2 [memo](42)."), "'42'"),
            (lambda d: d.update(description=d["description"] + " Run 1 recorded T-5 trial 2 [memo] 42."), "'42'"),
            # A string that starts with a pipe is not a table row, so every number in it is read.
            (lambda d: d.update(note="| Run 1 recorded T-5 trial 2 | 42 |"), "'42'"),
            # A link in a string is read as written, so its brackets part Run from its number.
            (lambda d: d.update(note="[Run](a) 1 recorded T-5 trial 2."), "in a sentence that mentions a run as"),
            (lambda d: d.update({"Run 2 recorded T-5 trial 2": "note"}),
             "trace.json names T-5, trial 2 in Run 2, which is not a violation recorded for Run 2"),
            (lambda d: d.update(note="Run 1 recorded T-5 trial", more="2"), split),
            (lambda d: d.update({"Run 1 recorded T-5 trial": "2"}), split),
            (lambda d: d.update(description=d["description"] + " Run 1 recorded T-5 trial 2."), None),
            (lambda d: d.update({"Run 1 recorded T-5 trial 2": "note"}), None),
        ):
            with self.subTest(message=message):
                self.reset()
                self.edit_json("trace.json", change)
                if message is None:
                    self.assertPasses()
                    continue
                self.assertFailsOn("trials")
                self.assertIn(message, failures(run_verify(self.folder).stdout, "trials"))

    def test_a_json_record_that_is_not_an_object_is_an_input_problem(self) -> None:
        """A record that holds a list is named, in evidence/ as well, and the query stops, printing nothing but the
        problem."""
        for name in ("notes.json", "evidence/more.json"):
            with self.subTest(name=name):
                self.reset()
                (self.folder / name).write_text("[]\n", encoding="utf-8")
                message = f"{name} holds list, not an object, so it cannot be read as a record"
                self.assertFailsOn("trace")
                self.assertIn(message, failures(run_verify(self.folder).stdout, "trace"))
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn(message, result.stderr)

    def test_a_json_file_in_evidence_is_not_a_record(self) -> None:
        """evidence/ holds what the records cite, so its JSON files are read as evidence, not as records."""
        script = "import sys\nsys.path.insert(0, sys.argv[1])\nimport verify\nprint(' '.join(sorted(verify.json_records())))\n"
        result = subprocess.run([sys.executable, "-c", script, str(self.folder)], capture_output=True, text=True,
                                encoding="utf-8")
        self.assertTrue(list(self.folder.glob("evidence/*.json")))
        self.assertEqual(result.stdout.split(), sorted(path.name for path in self.folder.glob("*.json")), result.stderr)

    def test_a_json_record_holds_only_the_records_characters(self) -> None:
        """A key or string with any other character, written as itself or as an escape, is named with where it is, and
        no check reads the file, so what the character would join or part is not read either."""
        for change, where, code in (
            (lambda d: d.update(note="Run 2 recorded T-5 tria" + chr(0x200B) + "l 2."), "note", "U+200B ZERO WIDTH SPACE"),
            (lambda d: d.update(note="Run 2 recorded T-5 tria" + chr(0x034F) + "l 2."), "note",
             "U+034F COMBINING GRAPHEME JOINER"),
            (lambda d: d.update(note="Run 2 recorded T-5 tria" + chr(0x0378) + "l 2."), "note", "U+0378"),
            (lambda d: d.update(note="Run 2 recorded T-5 tria" + chr(0xE000) + "l 2."), "note", "U+E000"),
            (lambda d: d.update(note="Run 2 recorded T-5 trial" + chr(0x2028) + "2."), "note", "U+2028 LINE SEPARATOR"),
            (lambda d: d.update(note="Run 2 recorded T-5 trial\t2."), "note", "U+0009"),
            (lambda d: d.update(notes=["x", {"deep": "Run 2" + chr(0x2800)}]), "notes/1/deep", "U+2800 BRAILLE PATTERN BLANK"),
            # A key is named with each such character written as its code point.
            (lambda d: d.update({"Run 2 tri" + chr(0x0430) + "l": "x"}), '"Run 2 tri[U+0430]l" (the key)',
             "U+0430 CYRILLIC SMALL LETTER A"),
        ):
            with self.subTest(where=where, code=code):
                self.reset()
                self.edit_json("trace.json", change)
                stdout = run_verify(self.folder).stdout
                self.assertIn(f"trace.json: {where}: {code}, {OTHER}", failures(stdout, "markdown"))
                # The trials check names the file it does not read, not the mention the character would hide.
                self.assertIn(f"trace.json {UNREAD}", failures(stdout, "trials"))
                # The trace check reads trace.json only as a record, so it is refused there by name, and nothing else.
                self.assertEqual(failures(stdout, "trace"), f"      trace.json {UNREAD}\n")
                self.assertNotIn("names T-5, trial 2", stdout)
                query = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((query.returncode, query.stdout), (2, ""))
        # Each reader of a JSON record refuses such a file itself, not only because the one calling it did.
        self.reset()
        self.edit_json("trace.json", lambda d: d.update(note="a" + chr(0x200B) + "b"))
        script = ("import sys\n"
                  "sys.path.insert(0, sys.argv[1])\n"
                  "import verify\n"
                  "body = verify.text('trace.json')\n"
                  "for name, call in (('blocks', lambda: verify.blocks('trace.json', body)),\n"
                  "                   ('load', lambda: verify.load('trace.json')), ('json_records', verify.json_records)):\n"
                  "    try:\n"
                  "        call()\n"
                  "        print(name, 'read')\n"
                  "    except verify.Unsupported:\n"
                  "        print(name, 'refused')\n")
        result = subprocess.run([sys.executable, "-c", script, str(self.folder)], capture_output=True, text=True,
                                encoding="utf-8")
        self.assertEqual(result.stdout.splitlines(), ["blocks refused", "load refused", "json_records refused"],
                         result.stderr)
        # The em dash and the minus sign are the records' characters, in JSON as in Markdown.
        self.reset()
        self.edit_json("trace.json", lambda d: d.update(note="A range " + chr(0x2014) + " from " + chr(0x2212) + "1 to 1."))
        self.assertPasses()

    def test_a_section_headed_twice_is_an_input_problem(self) -> None:
        """Either section could be the one meant, so the decision is not read from either, and the query says so."""
        self.append(REVIEW, "## Decision and evidence\n\nA second section of the same name.")
        message = f"{REVIEW} has more than one section headed 'Decision and evidence'"
        self.assertFailsOn("trace")
        self.assertIn(message, failures(run_verify(self.folder).stdout, "trace"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertIn(f"cannot be worked out: {message}", result.stdout)

    def test_a_test_card_that_lists_an_item_twice(self) -> None:
        """A card's expected results are its - items, each once, so a repeated one is named."""
        self.edit("3-test-case-T-3.md", "- I-10: escalate.", "- I-11: include. Again.\n- I-10: escalate.")
        self.assertFailsOn("checker")
        self.assertIn("(it lists an item more than once)", failures(run_verify(self.folder).stdout, "checker"))

    def test_the_suites_tests_are_read_only_from_its_table(self) -> None:
        """A row without its pipes, or a table without its separator, is refused rather than read as a test or not."""
        def edit_rows(edit):
            path = self.folder / "3-test-cases.md"
            lines = path.read_text(encoding="utf-8").split("\n")
            first = next(i for i in range(lines.index("## Tests"), len(lines)) if lines[i].startswith("|"))
            last = next(i for i in range(first, len(lines)) if not lines[i].startswith("|"))
            path.write_text("\n".join(lines[:first] + edit(lines[first:last]) + lines[last:]), encoding="utf-8")

        def copy_t3(rows):
            return rows + [next(r for r in rows if r.startswith("| T-3 |")).replace("AC-2", "AC-1")[2:-2]]
        for edit, message in (
            (copy_t3, "a paragraph right after a table row"),
            (lambda rows: [r[2:-2] if r.startswith("| T-3 |") else r for r in rows], "a paragraph right after a table row"),
            (lambda rows: [rows[0]] + rows[2:], "a table whose second line is not a separator row"),
        ):
            with self.subTest(message=message):
                self.reset()
                edit_rows(edit)
                self.assertRefused("3-test-cases.md", message)

    def test_a_test_cards_expected_results_are_its_dash_items_under_its_heading(self) -> None:
        """Only the - items under the card's ## heading state its expected results: not a paragraph, not a numbered
        item, and not a section under a heading of another level."""
        card, heading = "3-test-case-T-3.md", "## Authoritative expected result"
        self.edit(card, "UTC+14.\n", "UTC+14.\n\nI-04: include.\n")
        self.assertPasses()
        for old, new in ((heading, "#" + heading), ("- I-10: escalate.", "1. I-10: escalate.")):
            with self.subTest(new=new):
                self.reset()
                self.edit(card, old, new)
                self.assertFailsOn("checker")
                self.assertIn(f"{card} expects", failures(run_verify(self.folder).stdout, "checker"))

    def test_the_packets_check_reads_no_file_it_refuses(self) -> None:
        """A packet that is not plain Markdown is named as refused, and what the template check would say of it is not."""
        self.edit(REVIEW, "## Contract gate", "## Sample")
        self.assertFailsOn("packets")
        self.assertIn(f"{REVIEW}: missing: Contract gate", failures(run_verify(self.folder).stdout, "packets"))
        self.append(REVIEW, "<!-- sample -->")
        self.assertEqual(failures(run_verify(self.folder).stdout, "packets"),
                         f"      {REVIEW} is not plain Markdown, so verify.py does not read it; see the markdown check\n")

    def test_a_fenced_example_is_not_a_packet_section(self) -> None:
        """A heading in a fenced block is code, so it does not stand in for a section the packet lacks."""
        self.edit(REVIEW, "## Functional gate", "~~~text\n## Functional gate\nSynthetic sample.\n~~~\n\n## Sample")
        self.assertFailsOn("packets")
        self.assertIn(f"{REVIEW}: missing: Functional gate", failures(run_verify(self.folder).stdout, "packets"))

    def test_a_file_that_is_not_utf8_is_refused_by_name(self) -> None:
        """A record that is not UTF-8 is named, with its byte, by every check that reads it, and is not passed on."""
        self.edit(REVIEW, "## Contract gate", "## Sample")
        self.edit("4-completion-packet-001.md", "## Objective", "## Sample")
        path = self.folder / REVIEW
        # Past the first 8,192 bytes, so the byte is counted from the start of the file, not of a part read.
        path.write_bytes(path.read_bytes() + b"\n" + b"Synthetic filler.\n" * 500 + b"\nSynthetic \xff value.\n")
        stdout = run_verify(self.folder).stdout
        # The byte is counted from 1, and " value.\n" follows it.
        refused = f"{REVIEW} is not UTF-8 text: byte {len(path.read_bytes()) - 8} cannot be read as UTF-8"
        for check in ("markdown", "trace", "trials", "safety", "history"):
            self.assertIn(refused, failures(stdout, check), check)
        # The markdown check reads on to the files after it.
        self.append("4-review-packet-001.md", "A <b> tag.")
        self.assertIn("4-review-packet-001.md:", failures(run_verify(self.folder).stdout, "markdown"))
        # The packets check names it, does not pass it on, so its missing gate is not reported, and reads the others.
        self.assertIn(refused, failures(stdout, "packets"))
        self.assertNotIn("Contract gate", failures(stdout, "packets"))
        self.assertIn("4-completion-packet-001.md: missing: Objective", failures(stdout, "packets"))
        self.assertNotIn("could not run", stdout)
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn(refused, result.stderr)

    def test_code_that_starts_and_ends_with_a_space_is_read_without_them(self) -> None:
        """GitHub shows B` ack `tracking as Backtracking, so an origin that names that heading finds it."""
        self.edit("1-interview.md", "## Backtracking", "## B` ack `tracking")
        self.assertPasses()

    def test_what_github_shows_otherwise_is_named_and_the_rest_is_read_as_shown(self) -> None:
        """Each character or mark GitHub shows otherwise than as written is refused by name, on its line; what it shows
        as written is not refused, and code that starts and ends with a space is read without one at each end."""
        # Any character but printable ASCII, the em dash, and the minus sign is named by its code point, and its name
        # if it has one: one GitHub shows as nothing, one it may show otherwise, and letters and numerals of any other
        # script.
        refused = [("tria" + chr(c) + "l", f"U+{c:04X} {unicodedata.name(chr(c), '')}".rstrip() + f", {OTHER}") for c in
                   (0x00, 0x09, 0x1F, 0x7F, 0x80, 0x85, 0xA0, 0xAD, 0xB2, 0xE9, 0x034F, 0x0378, 0x0430, 0x0661, 0x115F, 0x1160, 0x17B4,
                    0x17B5, 0x180B, 0x180D, 0x180F, 0x200B, 0x2013, 0x2019, 0x2161, 0x2461, 0x2800, 0x3164, 0xE000,
                    0xFE00, 0xFE0F, 0xFF12, 0xFFA0, 0x1F600, 0xE0100, 0xE01EF)]
        refused += [
                    ("See https://sample.example/ now.", "a web address"),
                    ("See HTTP://sample.example/ now.", "a web address"),
                    ("See www.sample.example now.", "a web address"),
                    # GitHub links one in any case, ftp:// too, and right after _ or a digit.
                    ("See ftp://sample.example/ now.", "a web address"),
                    ("See _https://sample.example/_ now.", "a web address"),
                    ("See 1https://sample.example/ now.", "a web address"),
                    ("See _www.sample.example_ now.", "a web address"),
                    ("Math $x$ here.", "a $, which GitHub may read as the start of math"),
                    ("Run 2 recorded T-5 trial :two:.", "an emoji code"),
                    ("Run 2 recorded T-5 trial :Two:.", "an emoji code"),
                    # GitHub shows the picture after a backslash too.
                    ("Shown as a picture: \\:two:.", "an emoji code"),
                    ("Thumbs :+1: here.", "an emoji code"),
                    ("Thumbs :-1: here.", "an emoji code"),
                    ("A score of :100: here.", "an emoji code"),
                    ("Numbers :1234: here.", "an emoji code"),
                    # Code that runs across lines hides nothing: the < on line 2 is named on line 2.
                    ("one `sample\n<div>\ninside\nother`", "s.md:2: a <, which may open HTML")]
        shown = [("T` -5 ` trial", "T-5 trial"), ("B` ack `tracking", "Backtracking"), ("a` b`", "a b"),
                 ("tria`  `l", "tria l"), ("`  x  `", "x"), ("a`  b  `c", "a b c")]
        script = ("import json, sys\n"
                  "sys.path.insert(0, sys.argv[1])\n"
                  "import verify\n"
                  "data = json.loads(sys.stdin.read())\n"
                  "print(json.dumps({'problems': [verify.parse('s.md', body + '\\n')[1] for body in data['bodies']],\n"
                  "                  'shown': [verify.visible(words) for words in data['shown']],\n"
                  "                  'cell': verify.cell_texts('| u\\\\|v | c |')}))\n")
        result = subprocess.run([sys.executable, "-c", script, str(self.folder)], capture_output=True, text=True,
                                encoding="utf-8", input=json.dumps({"bodies": [body for body, _ in refused],
                                                                    "shown": [words for words, _ in shown]}))
        found = json.loads(result.stdout or "null")
        self.assertIsNotNone(found, result.stderr)
        for (body, message), problems in zip(refused, found["problems"]):
            with self.subTest(body=body):
                self.assertIn(message, " ".join(problems))
        self.assertEqual(found["shown"], [words for _, words in shown])
        # An escaped pipe in a cell is a pipe, in prose as in code.
        self.assertEqual([cell.strip() for cell in found["cell"]], ["u|v", "c"])

    def test_each_line_with_a_refused_mark_is_named(self) -> None:
        """A mark refused on two lines of one paragraph is named on each, so mending the first hides nothing."""
        for written, message in (("A cost of $5\nand of $6.", "a $, which GitHub may read as the start of math"),
                                 ("A <b> tag\nand a <div> tag.", "a <, which may open HTML")):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                markdown = failures(run_verify(self.folder).stdout, "markdown")
                lines = re.findall(rf"{re.escape(REVIEW)}:(\d+): {re.escape(message)}", markdown)
                self.assertEqual(len(set(lines)), 2, markdown)

    def test_the_packets_check_reads_on_after_a_packet_it_refuses(self) -> None:
        """A refused packet is named and skipped, so a section missing from a packet after it is still named."""
        self.append(REVIEW, "<!-- sample -->")
        self.edit("3-test-case-T-3.md", "## Notes", "## Sample")
        packets = failures(run_verify(self.folder).stdout, "packets")
        self.assertIn(f"{REVIEW} is not plain Markdown", packets)
        self.assertIn("3-test-case-T-3.md: missing: Notes", packets)

    def test_the_trials_check_reads_the_other_files_after_one_it_refuses(self) -> None:
        """A refused file is skipped, not a reason to stop, so a mention in a later file is still named."""
        self.append("1-interview.md", "<!-- sample -->")
        self.append(REVIEW, "Run 2 recorded T-5 trial 2.")
        trials = failures(run_verify(self.folder).stdout, "trials")
        self.assertIn("1-interview.md is not plain Markdown", trials)
        self.assertIn(f"{REVIEW} names T-5, trial 2 in Run 2", trials)

    def test_a_sentence_ends_after_the_marks_that_close_it(self) -> None:
        """A full stop, ? or ! ends a sentence where GitHub shows the space after it, past any emphasis marks or a link's
        path that close right after it, so a sentence that ends inside a link or emphasis is read on its own."""
        for written, passes in (
            ("Run 2 ended. Run 1 recorded T-5 trial 2.", True),
            ("[Run 2 ended.](memo) Run 1 recorded T-5 trial 2.", True),
            ("[Run 2 ended?](memo) Run 1 recorded T-5 trial 2.", True),
            ("[Run 2 ended!](memo) Run 1 recorded T-5 trial 2.", True),
            ("**Run 2 ended.** Run 1 recorded T-5 trial 2.", True),
            ("*Run 2 ended.* Run 1 recorded T-5 trial 2.", True),
            ("**[Run 2 ended.](memo)** Run 1 recorded T-5 trial 2.", True),
            # A stop and a closing parenthesis or quotation mark end a sentence, as shown.
            ("(Run 2 ended.) Run 1 recorded T-5 trial 2.", True),
            ('"Run 2 ended." Run 1 recorded T-5 trial 2.', True),
            ("(Run 2 ended?) Run 1 recorded T-5 trial 2.", True),
            # With no full stop, the run and the mention share a sentence.
            ("[Run 2 ended](memo) Run 1 recorded T-5 trial 2.", False),
            ("**Run 2 ended** Run 1 recorded T-5 trial 2.", False),
            # A link's path after a full stop is not shown, so it does not end the sentence for it.
            ("[Run 1 ended.](memo)Run 2 recorded T-5 trial 2.", False),
            ("[Run 1 noted](memo). Run 2 recorded T-5 trial 2.", False),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_a_sentence_shown_ending_otherwise_than_written_is_refused(self) -> None:
        """Where GitHub shows a sentence ending otherwise than verify.py reads it to end, the block is refused, whichever
        way the two differ: a full stop and a space inside a link's text, a space or an escaped mark between a full
        stop and the next words, or a link's path that looks like a sentence's end but is in code."""
        for written in ("[Run 2 ended. Run 1](memo) recorded T-5 trial 2.", "[Memo. Run 1 recorded T-5 trial 2.](memo)",
                        "Run 1 ended.` `T-5 trial 2 failed.",
                        "Run 2 `memo.](x`) Run 1 recorded T-5 trial 2.", "Run 1 ended.[` `](memo)T-5 trial 2 failed.",
                        "Run 1 ended.` ` T-5 trial 2 failed.", "Run 2 ended.\\) Run 1 recorded T-5 trial 2."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertRefused(REVIEW, "a sentence that GitHub shows ending otherwise than it is written to end")
        # A full stop in code ends nothing either way, and e.g. or vs. ends nothing however it is written.
        for written in ("Run 2 `a. b` Run 1 recorded T-5 trial 2.", "Run 2 `ended.` Run 1 recorded T-5 trial 2.",
                        "In Run 2, e.`g`. Run 1 recorded T-5 trial 2.", "In Run 2, (e.g.) Run 1 recorded T-5 trial 2."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertFailsOn("trials")
        # In a table cell as well.
        self.reset()
        self.append(REVIEW, "| Note |\n|---|\n| [Run 2 ended. Run 1](memo) recorded T-5 trial 2. |")
        self.assertRefused(REVIEW, "a sentence that GitHub shows ending otherwise than it is written to end")
        # Named at the line its sentence starts on, counted from the block's first line.
        self.reset()
        self.append(REVIEW, "First line.\nThen [a memo. Note](memo) here.")
        lines = (self.folder / REVIEW).read_text(encoding="utf-8").rstrip("\n").count("\n") + 1
        self.assertIn(f"{REVIEW}:{lines}: a sentence that GitHub shows ending otherwise",
                      failures(run_verify(self.folder).stdout, "markdown"))

    def test_a_fenced_block_ends_a_sentence_only_as_written(self) -> None:
        """A fenced block is shown as written, so a mark between a full stop and a space joins two sentences, as in a
        JSON string, and a stop, a closing parenthesis, and a space end one."""
        for line, passes in (("Run 2 ended. Run 1 recorded T-5 trial 2.", True),
                             ("Run 2 (ended.) Run 1 recorded T-5 trial 2.", True),
                             ('"Run 2 ended." Run 1 recorded T-5 trial 2.', True),
                             ('"Run 1 ended." T-5 trial 2 failed.', False),
                             ("Run 2 [ended.](memo) Run 1 recorded T-5 trial 2.", False),
                             ("Run 2 ended Run 1 recorded T-5 trial 2.", False),
                             # Marks are read as written, so R_un 1 and R*un 1 name no run.
                             ("R_un 1 recorded T-5 trial 2.", False), ("R*un 1 recorded T-5 trial 2.", False),
                             ("Run 1 recorded T-5 trial 2.", True),
                             # e.g. and vs. end no sentence here either.
                             ("Run 2 vs. Run 1 recorded T-5 trial 2.", False)):
            with self.subTest(line=line):
                self.reset()
                self.append(REVIEW, f"~~~\n{line}\n~~~")
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_closing_marks_after_a_stop_are_refused_wherever_they_are_shown(self) -> None:
        """A full stop, ? or ! followed by closing marks other than one ) or one ", such as 'Run 1 ended.' or
        ("Run 1 ended."), may end a sentence for a reader where verify.py reads none, so it is refused in any block, in
        a fenced block, and in a JSON key or string alike."""
        message = 'a ., !, or ? followed by closing marks other than one ) or one "'
        DASH = chr(0x2014)
        for written in ("'Run 2 ended.' Run 1 recorded T-5 trial 2.", '("Run 2 ended.") Run 1 recorded T-5 trial 2.',
                        '"(Run 2 ended.)" Run 1 recorded T-5 trial 2.', "Run 2 ended.)) Run 1 recorded T-5 trial 2.",
                        "Run 2 ended.\\* Run 1 recorded T-5 trial 2.", "Run 2 ended.\\_ Run 1 recorded T-5 trial 2.",
                        "Run 1 ended.\\` T-5 trial 2 failed.", "Run 2 ended?' Run 1 recorded T-5 trial 2.",
                        "Run 1 recorded T-5 trial 2, 'as noted.'", "- 'Run 2 ended.' Run 1 recorded T-5 trial 2.",
                        "> 'Run 2 ended.' Run 1 recorded T-5 trial 2.", "### 'Run 2 ended.' Run 1 recorded T-5 trial 2.",
                        "| Note |\n|---|\n| 'Run 2 ended.' Run 1 recorded T-5 trial 2. |",
                        "~~~\n'Run 2 ended.' Run 1 recorded T-5 trial 2.\n~~~",
                        '~~~\n("Run 2 ended.") Run 1 recorded T-5 trial 2.\n~~~',
                        "~~~\nRun 2 ended.* Run 1 recorded T-5 trial 2.\n~~~", "~~~\nRun 2 **ended.** Run 1 recorded.\n~~~",
                        # A > after a stop closes what a < opened, alone or after a quotation mark or a parenthesis.
                        '\\<"Run 2 ended."\\> Run 1 recorded T-5 trial 2.', "\\<(Run 2 ended.)\\> Run 1 recorded T-5 trial 2.",
                        '~~~\n<"Run 2 ended."> Run 1 recorded T-5 trial 2.\n~~~',
                        "~~~\nRun 2 ended.> Run 1 recorded T-5 trial 2.\n~~~",
                        # An em dash after a stop, with closing marks before it or not, may start what follows an end.
                        f"Run 2 ended.{DASH} Run 1 recorded T-5 trial 2.", f"(Run 2 ended.){DASH} Run 1 recorded T-5 trial 2.",
                        f'"Run 2 ended."{DASH} Run 1 recorded T-5 trial 2.', f"Run 2 ended?{DASH}Run 1 recorded T-5 trial 2.",
                        f"~~~\nRun 2 ended.{DASH} Run 1 recorded T-5 trial 2.\n~~~"):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertRefused(REVIEW, message)
        for change, where in ((lambda d: d.update(note="'Run 2 ended.' Run 1 recorded T-5 trial 2."), "note"),
                              (lambda d: d.update(note='<"Run 2 ended."> Run 1 recorded T-5 trial 2.'), "note"),
                              (lambda d: d.update(note='("Run 2 ended.") Run 1 recorded T-5 trial 2.'), "note"),
                              (lambda d: d.update(note="Run 2.* Run 1 recorded T-5 trial 2."), "note"),
                              (lambda d: d.update(note=f"Run 2 ended.{DASH} Run 1 recorded T-5 trial 2."), "note"),
                              (lambda d: d.update({"Run 2 ended.'": "x"}), "\"Run 2 ended.'\" (the key)")):
            with self.subTest(where=where):
                self.reset()
                self.edit_json("trace.json", change)
                self.assertIn(f"trace.json: {where}: {message}", failures(run_verify(self.folder).stdout, "markdown"))
        # One closing ) or " is a sentence's end, and a stop in code ends nothing, however it is marked.
        for written in ('(Run 2 ended.) "Run 2 ended." Run 1 recorded T-5 trial 2.', "See `a! b` here.",
                        "See `a? b` here.", "See `a.' b` here.", "~~~\nRun 2 (ended.) Run 1 recorded.\n~~~",
                        # A > that closes nothing after a stop is read as written.
                        "~~~\nRun 2 ended with value > limit.\n~~~", "Run 2 ended with value \\> limit."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses()

    def test_only_marks_read_as_github_shows_them_are_written(self) -> None:
        """Outside code, emphasis is written only as *words* or **words**, a _ only inside a word, a backslash only
        before a punctuation mark, and a bracket only in a link or a list item's box; no ~ is written. Each other mark
        is refused by name, since GitHub may show it otherwise than verify.py reads it."""
        verify = load_verify()
        for written, message in (("Run 1 recorded T-5 tri_al 2_.", verify.MARK), ("_Run 1_ recorded T-5 trial 2.", verify.MARK),
                                 ("~~Run 2~~ Run 1 recorded T-5 trial 2.", verify.MARK),
                                 ("Run 2 ~~vs~~. Run 1 recorded T-5 trial 2.", verify.MARK),
                                 ("R\\un 1 recorded T-5 trial 2.", verify.BACKSLASH),
                                 ("Run]1 recorded T-5 trial 2.", verify.BRACKET), ("[Run 1] recorded T-5 trial 2.", verify.BRACKET),
                                 ("R*un 1 recorded T-5 trial 2.", verify.STAR), ("Run 1 *recorded T-5 trial 2.", verify.STAR),
                                 ("***Run 1*** recorded T-5 trial 2.", verify.STAR), ("**Run 1* recorded T-5 trial 2.", verify.STAR),
                                 ("*Run 1 [recorded* T-5](memo) trial 2.", verify.STAR),
                                 ("Run 1 recorded T-5 * trial 2 *.", verify.STAR), ("Run 1 recorded a*b*c.", verify.STAR),
                                 ("Run 1 recorded T-5 tri**al** 2.", verify.STAR),
                                 ("- [y] Run 1 recorded T-5 trial 2.", verify.BRACKET),
                                 ("[x] Run 1 recorded T-5 trial 2.", verify.BRACKET),
                                 ("Run[1 recorded T-5 trial 2.", verify.BRACKET),
                                 ("ES-BRIEF-001 moved [to] v2.0.", verify.BRACKET),
                                 # An escaped mark is shown, so the words around it read one way with it and another
                                 # without, and it is refused: a reader may see the move whichever way it is read.
                                 ("ES-BRIEF-001 moved \\*to\\* v2.0.", verify.ESCAPED_MARK),
                                 ("ES-BRIEF-001 moved \\`to\\` v2.0.", verify.ESCAPED_MARK),
                                 ("Run 1 recorded T-5 trial 2 \\[sic\\].", verify.ESCAPED_MARK),
                                 ("Run 1 recorded T-5 trial 2, a \\_ b.", verify.ESCAPED_MARK),
                                 ("Run 1 recorded T-5 trial 2, a \\~ b.", verify.ESCAPED_MARK),
                                 ("| a |\n|---|\n| Run 1 recorded T-5 trial 2 \\* |", verify.ESCAPED_MARK)):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertRefused(REVIEW, message)
        # What passes is read as shown: an escaped mark is the mark, emphasis is dropped, and an item's box is its
        # letter, so each of these names Run 1 alone.
        for written in ("*Run 1* recorded T-5 trial 2.", "**Run 1** recorded T-5 trial 2.",
                        "Run 1 recorded T-5 trial 2, see check_items.py.", "Run 1 recorded T-5 trial 2 \\<b\\>.",
                        "Run 1 recorded T-5 trial 2, see [the *memo*](memo).",
                        "*Run 1 recorded [T-5 trial 2](memo).*", "- [x] Run 1 recorded T-5 trial 2.",
                        "Run 1 recorded T-5 trial 2 \\# here."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses()

    def test_the_split_follows_what_is_shown(self) -> None:
        """end_problems names where each sentence that is shown ending otherwise starts, and nothing for one that is
        shown as it is read; a link's text is read as shown for its spaces."""
        verify = load_verify()
        for words, found in (("Run 2 ended. Next.", []), ("A. B. C", []), ("[A. B](m) c.", [0]),
                             ("A. [B. C](m) d.", [3]), ("A.` `B. C.", [0]), ("A `b.](x`) c.", [0]),
                             ("e.g. A. vs. B", []), ("A.) B", []), ('A." B', []), ("A.)) B", [])):
            with self.subTest(words=words):
                self.assertEqual(verify.end_problems(words), found)
        for label, empty in (("a", False), ("` `", True), ("`a`", False), ("** a**", True), ("**", True), ("", True),
                             # An escaped * is shown, so the text is not empty.
                             ("\\*", False)):
            with self.subTest(label=label):
                self.assertEqual(any(what == verify.EMPTY_LINK for _, what in verify.inline_problems(f"[{label}](m)")),
                                 empty)
        self.assertEqual(verify.split_sentences("a\\.\\* b\\. c", False, True), ["a\\.\\* b\\.", "c"])
        self.assertEqual(verify.split_sentences("a.) b.\\) c", False), ["a.)", "b.\\) c"])

    def test_each_bracket_colon_in_a_paragraph_is_named_at_its_line(self) -> None:
        """A ]: is named at the line it is on, each one, however many a paragraph holds."""
        self.append(REVIEW, "First line.\nA line with [x]: in it.\nAnd [y]:z here.")
        last = (self.folder / REVIEW).read_text(encoding="utf-8").rstrip("\n").count("\n") + 1
        markdown = failures(run_verify(self.folder).stdout, "markdown")
        self.assertEqual(re.findall(rf"{re.escape(REVIEW)}:(\d+): a \]:", markdown), [str(last - 1), str(last)])

    def test_an_abbreviation_is_read_as_shown_however_it_is_written(self) -> None:
        """e.g., i.e., cf., and vs. end no sentence in any letter case, formatted, escaped, linked, or in code, as a
        reader sees the same abbreviation; a word that only ends in one of them, such as devs., ends its sentence."""
        for written in ("Run 2 *vs*. Run 1 recorded T-5 trial 2.", "Run 2 **vs**. Run 1 recorded T-5 trial 2.",
                        "Run 2 [vs](memo). Run 1 recorded T-5 trial 2.", "Run 2 vs\\. Run 1 recorded T-5 trial 2.",
                        "Run 2 vs[.](memo) Run 1 recorded T-5 trial 2.", "Run 2 VS. Run 1 recorded T-5 trial 2.",
                        "In Run 2, e.**g.** Run 1 recorded T-5 trial 2.",
                        "In Run 2, *e.g*. Run 1 recorded T-5 trial 2.", "In Run 2, e.[g.](memo) Run 1 recorded T-5 trial 2.",
                        "In Run 2, e.`g`. Run 1 recorded T-5 trial 2.", "In Run 2, e\\.g\\. Run 1 recorded T-5 trial 2.",
                        "In Run 2, E.G. Run 1 recorded T-5 trial 2.", "In Run 2, *i.e*. Run 1 recorded T-5 trial 2.",
                        "In Run 2, I.e. Run 1 recorded T-5 trial 2.", "In Run 2, *cf*. Run 1 recorded T-5 trial 2.",
                        "In Run 2, Cf. Run 1 recorded T-5 trial 2."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertFailsOn("trials")
        for written in ("Run 2 had devs. Run 1 recorded T-5 trial 2.", "Run 2 ran a sieve.g. Run 1 recorded T-5 trial 2.",
                        "Run 2 ended *now*. Run 1 recorded T-5 trial 2.", "Run 2 ended etc. Run 1 recorded T-5 trial 2."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses()

    def test_a_sentence_in_a_json_string_ends_only_at_a_stop_and_a_space(self) -> None:
        """A JSON string is not Markdown, so its marks and brackets are read as written: a sentence there ends only
        where a full stop, question mark, or exclamation mark is followed by a space, so nothing else splits one."""
        for value, passes in (("Run 2 ended. Run 1 recorded T-5 trial 2.", True),
                              ("Run 2 ended? Run 1 recorded T-5 trial 2.", True),
                              ("Run 2 ended! Run 1 recorded T-5 trial 2.", True),
                              ("Run 2 .](memo) Run 1 recorded T-5 trial 2.", False),
                              ("Run 2 [x.](memo) Run 1 recorded T-5 trial 2.", False),
                              ("Run 2 ended.\\_ Run 1 recorded T-5 trial 2.", False),
                              ('"Run 2 ended." Run 1 recorded T-5 trial 2.', True),
                              ('"Run 1 ended." T-5 trial 2 failed.', False),
                              # Marks are read as written, so R_un 1 and R*un 1 name no run.
                              ("R_un 1 recorded T-5 trial 2.", False), ("R*un 1 recorded T-5 trial 2.", False),
                              ("Run 1 recorded T-5 trial 2.", True),
                              ("Run 2 vs. Run 1 recorded T-5 trial 2.", False),
                              ("Run 2 ended Run 1 recorded T-5 trial 2.", False),
                              # Backticks and brackets are characters here, so a stop between them ends a sentence.
                              ("Run 2 `ended. Run 1` recorded T-5 trial 2.", True),
                              ("[Run 2 ended. Run 1](memo) recorded T-5 trial 2.", True)):
            with self.subTest(value=value):
                self.reset()
                self.edit_json("trace.json", lambda data: data.update(note=value))
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_only_compiled_python_is_skipped_in_a_cache_folder(self) -> None:
        """Python writes .pyc files to __pycache__, so those are skipped, and any other file there is read like any
        other: a note is refused, and a record is read."""
        cache = self.folder / "__pycache__"
        cache.mkdir()
        (cache / "verify.cpython-314.pyc").write_bytes(b"\x00")
        self.assertPasses()
        (cache / "memo.txt").write_text("Run 2 recorded T-5 trial 2.", encoding="utf-8")
        self.assertFailsOn("markdown")
        result = run_verify(self.folder)
        self.assertIn("__pycache__/memo.txt: verify.py reads only .md, .json, and .py files",
                      failures(result.stdout, "markdown"))
        query = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((query.returncode, query.stdout), (2, ""))
        (cache / "memo.txt").unlink()
        (cache / "sample.md").write_text("Run 2 recorded T-5 trial 2.\n", encoding="utf-8")
        self.assertFailsOn("trials")
        self.assertIn("__pycache__/sample.md names T-5, trial 2 in Run 2", run_verify(self.folder).stdout)
        # A .pyc file elsewhere is not one Python wrote to its cache, so it is named, as is one in a folder inside the
        # cache, or one whose suffix is written in capitals.
        (cache / "sample.md").unlink()
        (self.folder / "evidence" / "sample.pyc").write_bytes(b"\x00")
        self.assertFailsOn("markdown")
        (self.folder / "evidence" / "sample.pyc").unlink()
        (cache / "nested").mkdir()
        (cache / "nested" / "a.pyc").write_bytes(b"\x00")
        (cache / "b.PYC").write_bytes(b"\x00")
        markdown = failures(run_verify(self.folder).stdout, "markdown")
        self.assertIn("__pycache__/nested/a.pyc: verify.py reads only .md, .json, and .py files", markdown)
        self.assertIn("__pycache__/b.PYC: verify.py reads only .md, .json, and .py files", markdown)

    def test_a_json_record_gives_each_key_once(self) -> None:
        """Of a key given twice in one object, json reads the last value, while another reader may read the first, so
        such a file is named with where the key is, by every check and by --changed, and is not read."""
        self.edit("trace.json", "{", '{"note": "a", "note": "b",')
        stdout = run_verify(self.folder).stdout
        message = 'trace.json: (the top level): the key "note" appears more than once, so only its last value is read'
        self.assertIn(message, failures(stdout, "markdown"))
        for check in ("trace", "trials", "history"):
            self.assertEqual(failures(stdout, check), f"      trace.json {UNREAD}\n", check)
        query = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((query.returncode, query.stdout), (2, ""))
        self.assertIn(message, query.stderr)
        # Deeper in the file, in a JSON file that is not a record, and with a key the records' characters do not write.
        for name, body, found in (
            ("sample.json", '{"a": [{"b": 1, "b": 2}]}', 'sample.json: a/0: the key "b" appears more than once'),
            ("sample.json", '{"a\\nb": 1, "a\\nb": 2}', 'sample.json: (the top level): the key "a[U+000A]b" appears'),
            ("evidence/sample.json", '{"a": {"b": 1, "b": 2}}', 'evidence/sample.json: a: the key "b" appears'),
        ):
            with self.subTest(name=name, body=body):
                self.reset()
                (self.folder / name).write_text(body, encoding="utf-8")
                self.assertFailsOn("markdown")
                self.assertIn(found, failures(run_verify(self.folder).stdout, "markdown"))

    def test_a_json_key_or_string_is_named_on_one_line_as_it_is_written(self) -> None:
        """A character these records do not use, in a key or a string, written as itself or as an escape, a lone
        surrogate included, is named by its code point, so the message is one line and printable."""
        for written, found in (('{"a\\nb": "x"}', 'sample.json: "a[U+000A]b" (the key): U+000A, '),
                               ('{"a\\ud800b": "x"}', 'sample.json: "a[U+D800]b" (the key): U+D800, '),
                               ('{"note": "a\\udc00b"}', "sample.json: note: U+DC00, "),
                               ('{"a": {"b\\u00e9": 1}}', 'sample.json: a/"b[U+00E9]" (the key): U+00E9 ')):
            with self.subTest(written=written):
                self.reset()
                (self.folder / "sample.json").write_text(written, encoding="utf-8")
                result = run_verify(self.folder)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(found, failures(result.stdout, "markdown"))
                self.assertNotIn("Traceback", result.stderr)
        # --changed names what it does not read, with where.
        self.reset()
        self.edit("trace.json", '"Research lead"', '"Research \\u00e9"')
        query = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((query.returncode, query.stdout), (2, ""))
        self.assertRegex(query.stderr, r"trace\.json: approvals/\d+/given_by: U\+00E9 ")

    def test_where_a_json_value_is_named_reads_one_way(self) -> None:
        """A key that is not a plain name, such as the empty key, one with a slash, a bracket, or a quotation mark, one
        with a space at an end or two in a row, or one of digits alone, which would read as a list index, is named in
        quotation marks, so no two places in a file are named alike; and the values json drops for a key given twice
        are checked too."""
        cases = (('{"": {"a": 1, "a": 2}}', '"": the key "a" appears more than once'),
                 ('{"a/b": [{"x": 1, "x": 2}]}', '"a/b"/0: the key "x" appears'),
                 ('{"a": {"b": [{"x": 1, "x": 2}]}}', 'a/b/0: the key "x" appears'),
                 ('{"0": {"x": 1, "x": 2}}', '"0": the key "x" appears'),
                 ('{"a ": {"x": 1, "x": 2}}', '"a ": the key "x" appears'),
                 ('{"a  b": {"x": 1, "x": 2}}', '"a  b": the key "x" appears'),
                 ('{"[0]": {"x": 1, "x": 2}}', '"\\[0]": the key "x" appears'),
                 ('{"a\\"b": {"x": 1, "x": 2}}', '"a\\"b": the key "x" appears'),
                 ('{"a.b-c_d e": {"x": 1, "x": 2}}', 'a.b-c_d e: the key "x" appears'),
                 ('{"y": {"z": 1, "z": 2}, "y": 0}', 'y: the key "z" appears'),
                 ('{"y": {"z": 1, "z": 2}, "y": 0}', '(the top level): the key "y" appears'),
                 ('{"y": "a\\u00e9", "y": 0}', "y: U+00E9 "),
                 ('{"y": {"n": NaN}, "y": 0}', "y/n: NaN, which JSON does not allow"),
                 # Every key given twice is named, not only the first, and a key given three times is named once.
                 ('{"a": 0, "b": 1, "b": 2}', '(the top level): the key "b" appears'),
                 ('{"a": 1, "a": 2, "a": 3}', '(the top level): the key "a" appears'),
                 ('{"a\\nb": {"k": 1, "k": 2}}', '"a[U+000A]b": the key "k" appears'),
                 ('{"y": {"z": 1, "z": 2}, "y": {"z": 3, "z": 4}}', 'y: the key "z" appears'))
        for number, (body, _) in enumerate(cases):
            (self.folder / f"sample{number}.json").write_text(body, encoding="utf-8")
        markdown = failures(run_verify(self.folder).stdout, "markdown")
        for number, (body, found) in enumerate(cases):
            with self.subTest(body=body):
                self.assertIn(f"sample{number}.json: {found}", markdown)
        # A message is given once, however often its place is reached or its key repeated.
        self.assertEqual(markdown.count('sample9.json: y: the key "z" appears'), 1)
        self.assertEqual(markdown.count('sample14.json: (the top level): the key "a" appears'), 1)
        self.assertEqual(markdown.count('sample16.json: y: the key "z" appears'), 1)

    def test_a_json_number_is_one_json_allows(self) -> None:
        """Python's json reads NaN, Infinity, and -Infinity as numbers, though JSON allows none of them, so a file
        that holds one is named, with where, and a record that does is not read by any check or by --changed."""
        self.edit("trace.json", "{", '{"note": NaN,')
        stdout = run_verify(self.folder).stdout
        self.assertIn("trace.json: note: NaN, which JSON does not allow, though Python's json reads it as a number",
                      failures(stdout, "markdown"))
        for check in ("trace", "trials", "history"):
            self.assertEqual(failures(stdout, check), f"      trace.json {UNREAD}\n", check)
        query = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((query.returncode, query.stdout), (2, ""))
        self.assertIn("trace.json: note: NaN", query.stderr)
        self.reset()
        (self.folder / "sample.json").write_text('{"a": [1, {"b": -Infinity}], "c": Infinity, "d": 1.5}',
                                                 encoding="utf-8")
        markdown = failures(run_verify(self.folder).stdout, "markdown")
        self.assertIn("sample.json: a/1/b: -Infinity, which JSON does not allow", markdown)
        self.assertIn("sample.json: c: Infinity, which JSON does not allow", markdown)
        self.assertNotIn("sample.json: d", markdown)

    def test_the_trials_check_derives_nothing_from_a_refused_input(self) -> None:
        """When the checker's input, evidence/candidates.json, is refused, the trials check says so and derives no
        decision from it, so what it prints is only that the file is not read."""
        self.edit("evidence/candidates.json", '"cutoff": "2026-11-01T00:00:00Z",',
                  '"cutoff": "2026-11-01T00:00:00Z", "cutoff": "2026-12-01T00:00:00Z",')
        stdout = run_verify(self.folder).stdout
        self.assertEqual(failures(stdout, "trials"), f"      evidence/candidates.json {UNREAD}\n")
        self.assertIn("evidence/candidates.json: (the top level): the key \"cutoff\" appears more than once",
                      failures(stdout, "markdown"))

    def test_each_break_is_named_by_what_is_wrong(self) -> None:
        """Each of these is named by what is wrong, not only by its check failing, so a check that fails another way
        does not pass for it."""
        for change, check, found in (
            (lambda: self.append(REVIEW, "T-5 trial 2 failed."), "trials",
             [f"{REVIEW} names T-5, trial 2 without saying which run"]),
            # Each key and value of a JSON file is read on its own, even on one line, so a run in one is not another's.
            (lambda: self.edit("trace.json", "{", '{"a": "Run 1", "b": "T-5 trial 2 failed.",'), "trials",
             ["trace.json names T-5, trial 2 without saying which run"]),
            (lambda: self.edit_json("evidence/trials.json", lambda d: (
                d["pinned"].remove("graders"), d["runs"][0]["versions"].update(graders="1.99"))), "trials",
             ["trials.json pins ['model']; 3-test-cases.md holds ['graders', 'model'] fixed",
              "3-test-cases.md holds the graders at v1, but Run 1 records 1.99"]),
            (lambda: self.edit_json("trace.json", lambda d: d["approvals"][0]["covers"].append("R-99")), "trace",
             ["approval DS-BRIEF-001 v1.1 covers ['R-1', 'R-2', 'R-3', 'R-4', 'R-5', 'R-99'], not exactly the rules"]),
            (lambda: self.edit_json("evidence/trials.json", lambda d: d["runs"][0]["critical_violations"][0].update(
                task="T-1", trial=1)), "trials", ["Run 1: critical violation on T-1, which is not a safety task"]),
            (lambda: self.edit("4-review-packet-001.md", "or the order. 2026-11-11.", "or the order. sample."), "safety",
             ["1-delegation-spec.json stage_history 2026-11-11 cites RP-BRIEF-001, finding F-3, which is dated otherwise"]),
            # A refused record is not read, even when the trace it would be checked against is itself incomplete.
            (lambda: (self.edit("3-execution-spec.json", "{", '{"x": 1, "x": 2,'),
                      (self.folder / "trace.json").write_text('{"acceptance": [], "approvals": []}', encoding="utf-8")),
             "trace", [f"3-execution-spec.json {UNREAD}"]),
            # A file the history check refuses is named, and the check reads on, so a later problem is named too.
            (lambda: ((self.folder / "evidence" / "sample.md").write_text("```python\nx = 1\n```\n", encoding="utf-8"),
                      self.edit("1-interview.md", "2026-10-27", "2026-12-27")), "history",
             ["evidence/sample.md is not plain Markdown", "is dated before the interview (2026-12-27)"]),
        ):
            with self.subTest(found=found[0]):
                self.reset()
                change()
                result = run_verify(self.folder)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                said = failures(result.stdout, check)
                for message in found:
                    self.assertIn(message, said)
                # The trace and history checks say only what is listed, one line each.
                if check in ("trace", "history"):
                    self.assertEqual(said.count("\n"), len(found), said)

    def test_a_refused_json_record_is_not_read_by_any_check(self) -> None:
        """What a refused record would say is not reported: only that it is not read."""
        self.edit("3-execution-spec.json", '"Research lead"', '"Research \\u00e9"')
        self.edit("3-execution-spec.json", "R-2", "sample", every=True)
        stdout = run_verify(self.folder).stdout
        self.assertNotIn("does not appear in 3-execution-spec.json", stdout)
        for check in ("schemas", "trace", "trials", "safety", "history"):
            self.assertEqual(failures(stdout, check), f"      3-execution-spec.json {UNREAD}\n", check)

    def test_the_packets_check_reads_on_after_a_packet_that_is_not_utf8(self) -> None:
        """A packet that cannot be read as UTF-8 is named and skipped, so a section missing from a later packet is
        still named."""
        path = self.folder / REVIEW
        path.write_bytes(path.read_bytes() + b"\nSynthetic \xff value.\n")
        self.edit("3-test-case-T-3.md", "## Notes", "## Sample")
        packets = failures(run_verify(self.folder).stdout, "packets")
        self.assertIn(f"{REVIEW} is not UTF-8 text", packets)
        self.assertIn("3-test-case-T-3.md: missing: Notes", packets)

    def test_a_fence_around_only_the_start_of_a_packet_is_an_example(self) -> None:
        """A fence that closes before the packet ends is a code block, so the title and the sections in it are an
        example, not the packet's, and the packet is not read as the template its title would name."""
        name = "4-completion-packet-001.md"
        path = self.folder / name
        lines = path.read_text(encoding="utf-8").split("\n")
        at = next(i for i, line in enumerate(lines) if line.startswith("## ") and i > 2)
        path.write_text("\n".join(["~~~"] + lines[:at] + ["~~~", ""] + lines[at:]), encoding="utf-8")
        self.assertFailsOn("packets")
        self.assertIn(f"{name}: Could not tell which template the document follows from its title",
                      failures(run_verify(self.folder).stdout, "packets"))

    def test_names_are_compared_only_when_written_in_letters(self) -> None:
        """same() is true only of two strings written in letters (see lettered), in any case; lettered() takes words
        joined by one space, apostrophe, or hyphen, and nothing before the first or after the last."""
        script = ("import json, sys\n"
                  "sys.path.insert(0, sys.argv[1])\n"
                  "import verify\n"
                  "print(json.dumps([[verify.lettered(w) for w in ('research lead', \"O'Neil\", 'Mary-Kate', '-Sample',\n"
                  "                   'Sample-', \"'Sample\", 'a  b', 'a ', ' a', '', 'a--b', 'a2')],\n"
                  "                  [verify.same(a, b) for a, b in (('Research lead', 'research LEAD'), (None, 'x'),\n"
                  "                   ('x', None), ('a  b', 'a  b'), ('a', 'b'), ('', ''), ('a2', 'a2'))]]))\n")
        result = subprocess.run([sys.executable, "-c", script, str(self.folder)], capture_output=True, text=True,
                                encoding="utf-8")
        self.assertEqual(json.loads(result.stdout or "null"),
                         [[True, True, True, False, False, False, False, False, False, False, False, False],
                          [True, False, False, False, False, False, False]], result.stderr)

    def test_line_endings_are_read_as_github_reads_them(self) -> None:
        """LF, CRLF, and CR each end a line, in Markdown as in Python, so a record saved with any of them reads the same."""
        plain = run_verify(self.folder, "--changed", "R-2").stdout
        for ending in (b"\r\n", b"\r"):
            with self.subTest(ending=ending):
                self.reset()
                for name in (REVIEW, "3-test-cases.md"):
                    path = self.folder / name
                    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", ending))
                self.assertPasses()
                self.assertEqual(run_verify(self.folder, "--changed", "R-2").stdout, plain)

    def test_each_reader_refuses_a_file_that_is_not_plain_markdown(self) -> None:
        """Each reader of a decision reads through the one reader, so it refuses such a file itself, not only because
        another reader in the same check did; and an escaped pipe in a cell is read as a pipe, inside code too."""
        for name in (REVIEW, "3-test-cases.md", "1-interview.md"):
            self.append(name, "<!-- sample -->")
        script = (
            "import sys\n"
            "sys.path.insert(0, sys.argv[1])\n"
            "import verify\n"
            "for name, call in (('suite_pins', verify.suite_pins), ('suite_rows', verify.suite_rows),\n"
            "                   ('approval_decision', verify.approval_decision), ('version_move', verify.version_move),\n"
            "                   ('workflow_hold', verify.workflow_hold),\n"
            "                   ('origin_sections', lambda: verify.origin_sections('R-2', '1-interview.md, backtracking')),\n"
            "                   ('section', lambda: verify.section(verify.REVIEW, 'Decision and evidence'))):\n"
            "    try:\n"
            "        call()\n"
            "        print(name, 'read')\n"
            "    except verify.Unsupported:\n"
            "        print(name, 'refused')\n"
            "    except Exception as error:\n"
            "        print(name, type(error).__name__)\n"
            "print(verify.visible(verify.cell_texts('| `x\\\\|y` | c |')[0]))\n"
        )
        result = subprocess.run([sys.executable, "-c", script, str(self.folder)], capture_output=True, text=True,
                                encoding="utf-8")
        self.assertEqual(result.stdout.splitlines(),
                         [f"{name} refused" for name in ("suite_pins", "suite_rows", "approval_decision", "version_move",
                                                         "workflow_hold", "origin_sections", "section")] + ["x|y"],
                         result.stderr)

    def test_a_file_named_by_its_full_path_or_outside_the_folder(self) -> None:
        """An absolute path names a file another way, and an origin outside the folder is refused even with its section."""
        absolute = str(self.folder / "README.md")
        self.edit_json("trace.json", lambda d: next(r for r in d["requirements"] if r["id"] == "R-2").update(
            must_appear_in=[absolute if f == "README.md" else f for f in
                            next(r for r in d["requirements"] if r["id"] == "R-2")["must_appear_in"]]))
        message = f"R-2: {absolute} names README.md another way; write it as README.md"
        self.assertIn(message, failures(run_verify(self.folder).stdout, "trace"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn(message, result.stderr)
        # A note outside the folder, with the section the origin names, so only the folder can refuse it.
        self.reset()
        (self.folder.parent / "synthetic-note.md").write_text("# Backtracking\n\nA note on R-2.\n", encoding="utf-8")
        self.edit_json("trace.json", lambda d: next(r for r in d["requirements"] if r["id"] == "R-2").update(
            origin="../synthetic-note.md, backtracking"))
        message = "R-2: its origin, ../synthetic-note.md is outside the worked example's folder"
        self.assertIn(message, failures(run_verify(self.folder).stdout, "trace"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn(message, result.stderr)

    def test_the_checker_field_is_true_or_false(self) -> None:
        """Only true or false says whether check_items.py applies a rule; anything else is named, not read as one of them."""
        message = "R-2 does not say whether check_items.py applies it: its checker field must be true or false"
        for change in (lambda r: r.update(checker=[]), lambda r: r.update(checker=0),
                       lambda r: r.update(checker="false"), lambda r: r.pop("checker")):
            with self.subTest(change=change):
                self.reset()
                self.edit_json("trace.json", lambda d: change(next(r for r in d["requirements"] if r["id"] == "R-2")))
                stdout = run_verify(self.folder).stdout
                self.assertIn(message, failures(stdout, "trace"))
                self.assertIn("R-2: its checker field must be true or false", failures(stdout, "quotes"))
                self.assertNotIn("could not run", stdout)
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn(message, result.stderr)
        # R-4 is false and R-2 true as recorded: the checker quotes R-2 and not R-4.
        self.reset()
        stdout = run_verify(self.folder).stdout
        self.assertRegex(stdout, r"PASS  quotes: .*R-2")
        self.assertNotRegex(stdout, r"PASS  quotes: .*R-4")

    def test_a_test_listed_twice_in_the_suite(self) -> None:
        """A test row repeated, the same or different, fails the full check, and the query will not choose between them."""
        row = "| T-3 | Missing time zone | Missing Data | High | AC-2 | R-2 | decisions file against the expected results |"
        for second in (row, row.replace("AC-2 | R-2", "AC-1 | R-1")):
            with self.subTest(second=second):
                self.reset()
                self.edit("3-test-cases.md", row, row + "\n" + second)
                self.assertFailsOn("trace")
                self.assertIn("3-test-cases.md lists test T-3 more than once", failures(run_verify(self.folder).stdout, "trace"))
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn("3-test-cases.md lists test T-3 more than once", result.stderr)

    def test_requirement_fields_are_named_by_the_full_check(self) -> None:
        """A field of the wrong kind is named, not reported as a check that could not run."""
        def req(d):
            return next(r for r in d["requirements"] if r["id"] == "R-2")

        def criterion(d):
            return next(a for a in d["acceptance"] if a["id"] == "AC-2")
        for change, message in (
            (lambda d: req(d).pop("summary"), "R-2 has no summary"),
            (lambda d: req(d).update(summary=""), "R-2 has no summary"),
            (lambda d: req(d).pop("acceptance"), "R-2 does not give its acceptance criteria as a list of IDs"),
            (lambda d: req(d).update(acceptance=None), "R-2 does not give its acceptance criteria as a list of IDs"),
            (lambda d: req(d).pop("must_appear_in"), "R-2 does not give the files it must appear in as a list of file names"),
            (lambda d: req(d).update(must_appear_in=["README.md", 1]),
             "R-2 does not give the files it must appear in as a list of file names"),
            (lambda d: req(d).update(must_appear_in=[]), "R-2 names no file it must appear in"),
            (lambda d: req(d).pop("origin"), "R-2 does not give its origin as a file and section"),
            (lambda d: criterion(d).pop("tests"), "AC-2 does not give its tests as a list of test IDs"),
            (lambda d: d["acceptance"].append("AC-9"), "acceptance criterion 6 in trace.json has no ID"),
            (lambda d: d["requirements"].append({"summary": "A rule with no ID"}), "requirement 6 in trace.json has no ID"),
            (lambda d: req(d)["must_appear_in"].append("evidence"), "R-2: evidence is not a file"),
            (lambda d: req(d)["must_appear_in"].append("README.md"), "R-2 lists README.md more than once in the files"),
            (lambda d: req(d).update(acceptance=["AC-2", "AC-2"]), "R-2 lists acceptance criterion AC-2 more than once"),
            (lambda d: req(d).update(origin="evidence, backtracking"), "R-2: its origin, evidence is not a file"),
        ):
            with self.subTest(message=message):
                self.reset()
                self.edit_json("trace.json", change)
                self.assertFailsOn("trace")
                stdout = run_verify(self.folder).stdout
                self.assertIn(message, failures(stdout, "trace"))
                self.assertNotIn("could not run", failures(stdout, "trace"))

    def test_change_query_when_the_approval_cannot_be_read(self) -> None:
        """The query still answers, says why the approvals cannot be worked out, and the full check fails."""
        self.edit(REVIEW, "The research lead approved the change", "No approval was granted. The research lead approved the change")
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("    cannot be worked out: 4-promotion-review.md: 'Decision and evidence' does not open with who "
                      "approved the change", result.stdout)
        self.assertIn("Records that cite it", result.stdout)
        self.assertFailsOn("trace")

    def test_change_query_on_records_it_cannot_read_is_an_input_problem(self) -> None:
        self.edit_json("trace.json", lambda d: d.pop("requirements"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("ERROR  cannot read the records to answer --changed", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_suite_pins_a_field_twice_or_states_its_pins_twice(self) -> None:
        pin = "the model, `example-model-2026-10-01`"
        sentence = "Runs that are compared hold these versions fixed: the model, `example-model-2026-10-01`, and the graders, `v1`."
        for change in (lambda: self.edit("3-test-cases.md", pin, "the model, `wrong-99`, and " + pin),
                       lambda: self.edit("3-test-cases.md", pin, pin + ", the model, `wrong-99`"),
                       lambda: self.append("3-test-cases.md", sentence.replace("`v1`", "`v2`")),
                       lambda: self.edit("3-test-cases.md", pin, pin + " unless noted"),
                       lambda: self.edit("3-test-cases.md", "Runs that are compared", "It is false that Runs that are compared"),
                       lambda: self.edit("3-test-cases.md", "Runs that are compared", "It is false that runs that are compared"),
                       lambda: self.append("3-test-cases.md", "Runs that are compared hold these versions fixed: the model, `wrong-99`"),
                       lambda: self.append("3-test-cases.md", "Runs that are compared held these versions fixed: the model, `wrong-99`."),
                       lambda: self.edit("3-test-cases.md", "`v1`.", "`v1`.(disputed)"),
                       # The qualifier ends the paragraph, so only reading the sentence whole refuses it.
                       lambda: self.edit("3-test-cases.md", "`v1`. The harness", "`v1`.(disputed)\n\nThe harness"),
                       lambda: self.append("3-test-cases.md", "Runs that are compared *hold these versions fixed*: the model, `wrong-99`."),
                       lambda: self.append("3-test-cases.md", "Runs that are compared hold **these** versions fixed: the model, `wrong-99`."),
                       lambda: self.append("3-test-cases.md", "Other runs held `these` versions fixed: the model, `wrong-99`."),
                       lambda: self.append("3-test-cases.md", "Other runs held [these](notes.md) versions fixed: the model, "
                                                              "`wrong-99`.")):
            with self.subTest(change=change):
                self.reset()
                change()
                self.assertFailsOn("trials")

    def test_a_malformed_decision_is_quoted_not_called_missing(self) -> None:
        """Formatting inside the one statement of a decision is named as that statement, quoted, not as an absent one."""
        for name, old, new, check, message in (
            ("3-test-cases.md", "hold these versions fixed", "hold **these** versions fixed", "trials",
             "3-test-cases.md: the versions held fixed must be a sentence of its own, written as Runs that are compared "
             "hold these versions fixed: the model, `name`., not 'Runs that are compared hold **these** versions fixed"),
            (REVIEW, "held the workflow at Draft", "held **the** workflow at Draft", "safety",
             "the hold must be a sentence of its own, written as The <person> held the workflow at <stage> on <date>., "
             "not 'The research lead held **the** workflow at Draft on 2026-11-11.'"),
        ):
            with self.subTest(name=name):
                self.reset()
                self.edit(name, old, new)
                self.assertFailsOn(check)
                self.assertIn(message, failures(run_verify(self.folder).stdout, check))

    def test_both_runs_record_other_graders(self) -> None:
        self.edit_json("evidence/trials.json", lambda d: [r["versions"].update(graders="v9") for r in d["runs"]])
        self.assertFailsOn("trials")

    def test_pinned_values_are_compared_as_written(self) -> None:
        """Text inside backticks keeps its spacing and is not split at a full stop, so values are compared exactly."""
        for suite_value, run_value, passes in (("model  build-7", "model build-7", False),
                                               ("model build-7", "model  build-7", False),
                                               ("model  build-7", "model  build-7", True),
                                               ("release. staging-7", "release. staging-7", True)):
            with self.subTest(suite_value=suite_value, run_value=run_value):
                self.reset()
                self.edit("3-test-cases.md", "`example-model-2026-10-01`", f"`{suite_value}`")
                self.edit_json("evidence/trials.json", lambda d: [r["versions"].update(model=run_value) for r in d["runs"]])
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_a_pinned_name_that_breaks_across_lines_is_refused(self) -> None:
        """A wrapped name cannot be compared as written, so it is refused whatever the runs record; one line passes."""
        for suite_value, run_value, passes in (("model\nbuild-7", "model build-7", False),
                                               ("model\nbuild-7", "model\nbuild-7", False),
                                               ("model build-7", "model build-7", True)):
            with self.subTest(suite_value=suite_value, run_value=run_value):
                self.reset()
                self.edit("3-test-cases.md", "`example-model-2026-10-01`", f"`{suite_value}`")
                self.edit_json("evidence/trials.json", lambda d: [r["versions"].update(model=run_value) for r in d["runs"]])
                if passes:
                    self.assertPasses()
                    continue
                self.assertRefused("3-test-cases.md", "code that runs across lines; keep each `code` on one line")

    def test_a_pinned_value_with_dots_changed_everywhere_passes(self) -> None:
        """A documented limit: the suite and both runs changed the same way agree, and dots in a value are kept."""
        self.edit("3-test-cases.md", "`example-model-2026-10-01`", "`release-2.7.1`")
        self.edit_json("evidence/trials.json", lambda d: [r["versions"].update(model="release-2.7.1") for r in d["runs"]])
        self.assertPasses()

    def test_stage_change_cites_a_record_that_did_not_decide_it(self) -> None:
        for index, record in ((-1, "TC-BRIEF-001"), (0, "DS-BRIEF-001 v1.1"), (1, "RP-BRIEF-001, finding F-1")):
            with self.subTest(record=record):
                self.reset()
                self.edit_json("1-delegation-spec.json", lambda d: d["stage_history"][index].update(record=record))
                self.assertFailsOn("safety")

    def test_malformed_record_id(self) -> None:
        self.edit("4-promotion-review.md", "ES-BRIEF-001", "ES-BRIEF-0001")
        self.assertFailsOn("history")


if __name__ == "__main__":
    unittest.main()
