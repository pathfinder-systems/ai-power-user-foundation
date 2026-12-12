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
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f"FAIL  {check}", result.stdout)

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
        """A JSON string is read as text, so a line break inside it does not hide the mention."""
        def blame(d):
            d["revision_history"][-1]["change"] = d["revision_history"][-1]["change"].replace(
                "in Run 1, trial 2 of T-5", "in Run 2, T-5,\ntrial 2")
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

    def test_incident_wrapped_inside_a_json_string(self) -> None:
        """A line break inside a JSON string is a space, so a wrapped mention is still read."""
        for written, passes in (("in Run 2, T-5 trial\n2", False), ("in Run 2, trial 2 of\nT-5", False),
                                ("in Run 2, T-5 trial" + chr(0x2028) + "2", False), ("in Run 1, T-5 trial\n2", True)):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.edit_json("1-delegation-spec.json", lambda d: d["revision_history"][-1].update(
                    change=d["revision_history"][-1]["change"].replace("in Run 1, trial 2 of T-5", written)))
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_incident_in_a_json_string_that_names_two_runs(self) -> None:
        for written in ("in Run 1 and Run 2, trial 2 of T-5", "in Run 1 and 2, trial 2 of T-5"):
            with self.subTest(written=written):
                self.reset()
                self.edit_json("1-delegation-spec.json", lambda d: d["revision_history"][-1].update(
                    change=d["revision_history"][-1]["change"].replace("in Run 1, trial 2 of T-5", written)))
                self.assertFailsOn("trials")

    def test_incident_in_a_block_quote(self) -> None:
        """A quote is read without its markers, as a block of its own, and in a list item as well."""
        for written, passes in (
            ("> Run 2 recorded T-5,\n> trial 2.", False),
            ("> Run 2 recorded T-5,\ntrial 2.", False),
            ("Run 1 documented the finding\n> T-5 trial 2 was observed.", False),
            ("> Run 1 recorded T-5,\n> trial 2.", True),
            ("- > Run 1 recorded\n  > T-5 trial 2.", True),
            ("- > Run 2 recorded\n  > T-5 trial 2.", False),
            ("- > Run 2 recorded T-5 trial\n  > 2.", False),
            ("> - Run 1 recorded\n>   T-5 trial 2.", True),
            ("- Run 1 recorded\n  > T-5 trial 2.", False),
            ("Run 1 documented the finding\n- T-5 trial 2 was observed.", False),
            ("> Run 1 documented the finding\n> - T-5 trial 2 was observed.", False),
            # A line without the markers that continues a quoted paragraph belongs to it, as in Markdown.
            ("> Run 1 recorded\nT-5 trial 2.", True),
            ("> Run 2 recorded\nT-5 trial 2.", False),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_incident_split_between_blocks(self) -> None:
        """A mention split between blocks, or partly read as a list marker, heading, or table cell, fails for either run."""
        for written in ("Run 1 recorded T-5,\n> trial 2.", "Run 2 recorded T-5,\n> trial 2.",
                        "Run 1 recorded T-5 trial\n2. The next item.", "Run 2 recorded T-5 trial\n2. The next item.",
                        "Run 2 recorded T-5\n- trial 2 of it.", "Run 2 recorded T-5\n\ntrial 2.",
                        "Run 2 recorded T-5 trial\n## 2", "Run 1 recorded T-5 trial\n## 2",
                        "Run 2 recorded T-5 trial\n| 2 |", "Run 1 recorded T-5 trial\n| 2 |",
                        # A heading's underline or closing marks end it, so the number after them is another block.
                        "Run 2 recorded T-5 trial\n===\n2.", "Run 1 recorded T-5 trial\n===\n2.",
                        "Run 1 recorded T-5 trial\n---\n2.", "## Run 2 recorded T-5 trial ##\n2.",
                        "## Run 1 recorded T-5 trial ##\n2."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertFailsOn("trials")
                self.assertIn("splits T-5, trial 2", run_verify(self.folder).stdout)
        self.reset()
        self.edit_json("evidence/trials.json", lambda d: d["runs"][-1].update(note="Run 2 recorded T-5", later="trial 2."))
        self.assertFailsOn("trials")

    def test_incident_whole_in_a_heading_or_table_row(self) -> None:
        """A whole mention in a heading, however it is marked, or a table row, with or without outer pipes, is read."""
        for run, passes in (("Run 1", True), ("Run 2", False)):
            for written in (f"## {run} recorded T-5 trial 2", f"| {run} | T-5, trial 2 |",
                            f"{run} recorded T-5 trial 2.\n===", f"## {run} recorded T-5 trial 2. ##",
                            f"| Run | Count | Incident |\n|---|---|---|\n| {run} | 2 | T-5, trial 2 |",
                            f"Run | Count | Incident\n---|---|---\n{run} | 2 | T-5, trial 2",
                            f"| Run | Count | Incident |\n|:--|--:|---|\n{run} | 2 | T-5, trial 2",
                            # A table ends at a heading, a list item, or a quote; the paragraph after is read whole.
                            f"| a | b |\n|---|---|\n| x | y |\n## Notes\n{run} recorded T-5\ntrial 2.",
                            f"| a | b |\n|---|---|\n| x | y |\n- an item\n{run} recorded T-5\ntrial 2.",
                            f"| a | b |\n|---|---|\n| x | y |\n> {run} recorded T-5\n> trial 2.",
                            # The header row is a row, so its count is a column value too.
                            f"{run} | 2 | T-5 trial 2\n---|---|---\nx | y | z",
                            f"Text\n{run} | 2 | T-5 trial 2\n---|---|---\nx | y | z"):
                with self.subTest(written=written):
                    self.reset()
                    self.append(REVIEW, written)
                    self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_a_separator_row_with_other_cells_makes_no_table(self) -> None:
        """A header and separator with different numbers of cells are a paragraph, so no cell is a column value.

        Outer pipes change nothing, and a pipe a backslash escapes divides no cells.
        """
        for written, passes in (
            ("Run | Count | Incident\n---|---\nRun 1 | 2 | T-5, trial 2", False),
            ("| Run | Count | Incident |\n|---|---|\n| Run 1 | 2 | T-5, trial 2 |", False),
            ("| Run | Count | Incident |\n|---|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |", False),
            ("Run \\| ID | Count | Incident\n---|---|---\nRun 1 | 2 | T-5, trial 2", True),
            ("| Run \\| ID | Count | Incident |\n|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |", True),
            ("| Run \\| ID | Count | Incident |\n|---|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |", False),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")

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
            # A link in code is shown as written, so its title is read.
            ('`[x](https://brief.example/ "Run 2")` Run 1 recorded T-5 trial 2.', False),
            ("~~~\n<!-- Run 2 recorded T-5 trial 2 -->\n~~~", False),
            # A fence closes only at a fence of its kind at least as long, so ``` inside ```` is code.
            ("````\n```\n<!-- Run 2 recorded T-5 trial 2 -->\n````", False),
            # The fences of two blocks in a row are not read as one code span.
            ("```\nRun 2 recorded T-5 trial 2\n```\n```\nnote\n```", False),
            # An escaped < starts no tag, so what follows it is shown.
            ('\\<span title="Run 2"> Run 1 recorded T-5 trial 2.', False),
            ("`Run 1 recorded T-5 trial 2`", True),
            ("```\nRun 1 recorded T-5 trial 2\n```", True),
            # A full stop inside code does not end the sentence.
            ("Run 1, per `check. items`, recorded T-5 trial 2.", True),
            ("Run 1, per ``check. items``, recorded T-5 trial 2.", True),
            # A backslash at the end of a line is a line break, so the mention runs on across it.
            ("Run 2 recorded T-5 trial\\\n2.", False),
            # Two backslashes are one shown, so the bracket after them opens a link, whose path is not read.
            ("Run 1 recorded T-5 trial 2 in \\\\[the notes](notes/42.md).", True),
            # A fence closes only at a fence of its kind with nothing after it, so the < stays in code, unrefused.
            ("~~~\n```\nRun 1 recorded T-5 trial 2 <b>\n~~~", True),
            ("```\n~~~\nRun 1 recorded T-5 trial 2 <b>\n```", True),
            ("~~~\n~~~still-code\nRun 1 recorded T-5 trial 2 <b>\n~~~", True),
            ("````\n```\nRun 1 recorded T-5 trial 2 <b>\n````", True),
            # A fenced block is a block of its own, so a run before or after it is not in its sentences.
            ("Run 1 recorded\n```\nT-5 trial 2\n```", False),
            ("```\nRun 1 recorded\n```\nT-5 trial 2.", False),
            # A paragraph's last line is a table's header, with or without a pipe, as GitHub reads it.
            ("The log reads:\n| Run | Incident |\n|---|---|\n| Run 1 | T-5, trial 2 |", True),
            ("Run 2 notes\n|---|\n| Run 1 recorded T-5 trial 2 |", True),
        ):
            with self.subTest(written=written, passes=passes):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses() if passes else self.assertFailsOn("trials")

    def test_markdown_other_than_plain_is_refused_by_name(self) -> None:
        """What GitHub would show otherwise than as written is refused by name, in any file; code may hold anything."""
        html = "a <, which may open HTML, a comment, or a link"
        link = "a link not written [text](path)"
        definition = "a link reference definition or footnote"
        indented = "a line indented four spaces or more, or by a tab"
        marker = "five spaces or more after a quote or list marker"
        for name, written, message in (
            (REVIEW, "Run 1 <!-- and Run 2 --> recorded T-5 trial 2.", html),
            (REVIEW, "<span>Run 1</span> recorded T-5 trial 2.", html),
            (REVIEW, "See <https://brief.example/>.", html),
            (REVIEW, "Note that a < b.", html),
            # Two backslashes show one, so the < after them is not escaped.
            (REVIEW, "One is shown: \\\\<b>.", html),
            # Backticks with a backtick after them on their line open no fence, so the < under them is outside code.
            (REVIEW, "``` a`b\nSee <b>.\n```", html),
            ("README.md", "<!--\n\nES-BRIEF-001 moved to v2.0.\n\n-->", html),
            ("3-test-cases.md", "| Note | Detail |\n|---|---|\n| x | <b>y</b> |", html),
            # A fence closes at a fence of its kind with only spaces after it, so the < after it is outside code.
            (REVIEW, "~~~\nnote\n~~~   \nSee <b>.", html),
            (REVIEW, "Run 1 recorded T-5 trial &#50;.", "a character reference, such as &amp; or &#50;"),
            (REVIEW, "![The chart](chart.png)", "an image, whose text is not shown"),
            (REVIEW, 'See [the notes](notes.md "Run 2").', link),
            (REVIEW, "See [the notes](https://brief.example/notes_(new)).", link),
            (REVIEW, "See [the notes](<notes.md>).", link),
            (REVIEW, "See [the notes](notes\\ 2.md).", link),
            (REVIEW, "See [[the notes]](notes.md).", link),
            (REVIEW, "See [the [notes](a.md)](b.md).", link),
            # An escaped bracket opens no link, so what follows it is not one.
            (REVIEW, "See \\[the notes](notes.md).", link),
            (REVIEW, "See [the notes][doc].\n\n[doc]: https://reference.example/", definition),
            (REVIEW, "See the note.[^1]\n\n[^1]: A note.", definition),
            (REVIEW, "> ```\n> Run 1 recorded T-5 trial 2.\n> ```", "a fenced code block inside a quote or list item"),
            (REVIEW, "- ~~~\n  note", "a fenced code block inside a quote or list item"),
            (REVIEW, "    Run 1 recorded T-5 trial 2.", indented),
            (REVIEW, "\tRun 1 recorded T-5 trial 2.", indented),
            (REVIEW, ">     Run 1 recorded T-5 trial 2.", marker),
            (REVIEW, "-     Run 1 recorded T-5 trial 2.", marker),
            (REVIEW, "| Note | Detail |\n|---|---|\n| x | y | z |", "a table row with more cells than its header"),
        ):
            with self.subTest(name=name, written=written):
                self.reset()
                self.append(name, written)
                result = run_verify(self.folder)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(f"{name}: {message}", failures(result.stdout, "markdown"))
        # Nothing reads a file that is not plain Markdown: the checks that read it say so, and the query stops.
        self.reset()
        self.append(REVIEW, "<!--\n\nThe research lead approved the change on 2026-11-18 at stage **Recommend**.\n\n-->")
        stdout = run_verify(self.folder).stdout
        for check in ("trace", "trials"):
            self.assertIn(f"{REVIEW} is not plain Markdown, so verify.py does not read it; see the markdown check",
                          failures(stdout, check))
        # The trials check reads the other files, and says which one it skipped, rather than stopping.
        self.assertNotIn("could not run", failures(stdout, "trials"))
        result = run_verify(self.folder, "--changed", "R-2")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn(f"{REVIEW}: {html}", result.stderr)

    def test_plain_markdown_and_code_are_not_refused(self) -> None:
        """Code, escaped marks, and what plain Markdown uses pass, and a JSON string is not Markdown."""
        for written in ("R&D notes; see [the notes](notes.md).",
                        "Note that a \\< b.",
                        'The log shows `<b>`, `&amp;`, `[x](y "t")`, ``![x](y)``, and `[^1]: z` as written.',
                        "```\n<!-- note -->\n[x](y \"t\")\n    indented\n| a | b | c |\n```",
                        "> Quoted, with `code` and [a link](notes.md).",
                        "   - An item indented three spaces.",
                        "``` a`b opens no fence, so this line is prose.",
                        "~~~ <b>\nA fence's opening line is code too.\n~~~",
                        "| Note | Detail |\n|---|---|\n| x |",
                        "- [x] A ticked item, and [a word] in brackets."):
            with self.subTest(written=written):
                self.reset()
                self.append(REVIEW, written)
                self.assertPasses()
        self.reset()
        self.edit_json("evidence/trials.json", lambda d: d["runs"][-1].update(note="a <b> c &amp; d <!-- e -->"))
        self.assertPasses()

    def test_a_heading_underline_ends_its_paragraph(self) -> None:
        """A run named in an underlined heading is not in the sentence after the underline."""
        for underline in ("===", "---"):
            with self.subTest(underline=underline):
                self.reset()
                self.append(REVIEW, f"Run 1 recorded\n{underline}\nT-5 trial 2 in the deny log.")
                self.assertFailsOn("trials")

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
            ("| Run 1 and 2 | T-5, trial 2 |", False),
            # Numbers in other notations: Roman numerals in either case, Unicode numerals, and larger words.
            ("Run 1 and II recorded T-5 trial 2.", False),
            ("Run 1 and ii recorded T-5 trial 2.", False),
            ("Run 1 and XIII recorded T-5 trial 2.", False),
            ("Run 1 and " + chr(0x2161) + " recorded T-5 trial 2.", False),
            ("Run 1 and " + chr(0xB2) + " recorded T-5 trial 2.", False),
            ("Run 1 and " + chr(0x2461) + " recorded T-5 trial 2.", False),
            ("Run 1 and " + chr(0xFF12) + " recorded T-5 trial 2.", False),
            ("Run 1 and thirteen recorded T-5 trial 2.", False),
            ("Run 1 and TWENTY-ONE recorded T-5 trial 2.", False),
            ("Run 1 alongside the Thirteenth recorded T-5 trial 2.", False),
            ("Run 1 and [2](https://brief.example/runs) recorded T-5 trial 2.", False),
            ("| Run 1, 2026-11-11 | T-5, trial 2 |", True),
            ("Run 1 recorded T-5 trial 2 on 2026-11-11, under R-4 and DS-BRIEF-001 v1.0.", True),
            # A link's path is not shown, so its numbers are not read; I, and words such as CI, are not numerals.
            ("Run 1 [notes](https://brief.example/issue/42) recorded T-5 trial 2.", True),
            ("I recorded T-5 trial 2 in Run 1.", True),
            ("In Run 1, CI recorded T-5 trial 2.", True),
            # A documented limit: in a table row, a cell that names neither the task and trial nor a run is a column value.
            ("| Run | Count | Incident |\n|---|---|---|\n| Run 1 | 2 | T-5, trial 2 |", True),
            # With no separator row under it, a line with pipes is a sentence, and each of its numbers is read.
            ("| Run 1 | 2 | T-5, trial 2 |", False),
            # A full stop inside code does not end a cell's sentence, so the number in it is read with the mention.
            ("| Run | Incident |\n|---|---|\n| Run 1 | `build 7. ok` T-5 trial 2 |", False),
            ("| Run 1 |\n| 2 | T-5, trial 2 |", False),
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
                       # The phrase is read as Markdown shows it, through formatting and invisible characters.
                       lambda: self.append(REVIEW, "The copy editor **held** the workflow at Observe."),
                       lambda: self.append(REVIEW, "The copy editor holds `the` workflow at Observe."),
                       lambda: self.append(REVIEW, "The copy editor holds [the](notes.md) workflow at Observe."),
                       lambda: self.append(REVIEW, "The copy editor holds [the] workflow at Observe."),
                       lambda: self.append(REVIEW, "The copy editor is hol" + chr(0xAD) + "ding the workflow at Observe.")):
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

    def test_a_line_break_inside_the_hold_is_a_space(self) -> None:
        """A backslash at the end of a line shows a line break, so the hold sentence still reads whole across it."""
        self.edit(REVIEW, "held the workflow at Draft on", "held the workflow at Draft\\\non")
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
            # Escaped emphasis characters count as nothing, as formatting ones do: a reader still sees the phrase.
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved \\*to\\* v2.0."), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved \\`to\\` v2.0."), twice),
            # A word in brackets that is not a link is read as the word, and code in a fenced block as written.
            (lambda: self.append(REVIEW, "ES-BRIEF-001 moved [to] v2.0."), twice),
            (lambda: self.append(REVIEW, "```\nES-BRIEF-001 moved `to` v2.0.\n```"), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 [moved to](notes.md) v2.0."), twice),
            (lambda: self.append(REVIEW, "```\nES-BRIEF-001 moved to v2.0.\n```"), twice),
            (lambda: self.append(REVIEW, "ES-BRIEF-001 mo" + chr(0x200B) + "ved to v2.0."), twice),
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
                        move.replace("move", "moved"), move.replace("move", "mo" + chr(0x200B) + "ve")):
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
            lambda: self.append(REVIEW, "The copy editor approves [the] change."),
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

    def test_conditions_numbered_with_a_parenthesis_are_counted(self) -> None:
        for mark in ("1", "2", "3"):
            self.edit(REVIEW, f"\n{mark}. **", f"\n{mark}) **")
        self.assertPasses()

    def test_conditions_are_counted_at_the_first_level_of_the_list(self) -> None:
        """Indented items, a tab after the number, a nested list, and a fenced example leave three conditions three."""
        table = "\n| Run | Date |"

        def each(old: str, new: str):
            return lambda: [self.edit(REVIEW, old.format(n=n), new.format(n=n)) for n in "123"]
        for change, passes in (
            (each("\n{n}. **", "\n  {n}. **"), True),
            (each("\n{n}. **", "\n   {n}. **"), True),
            (each("\n{n}. **", "\n{n}.\t**"), True),
            (lambda: self.edit(REVIEW, "(R-4). ", "(R-4).\n   1. The research lead posts it.\n   2. No one else does.\n"), True),
            (lambda: self.edit(REVIEW, table, "\n~~~text\n1. Completed\n~~~\n" + table), True),
            (lambda: self.edit(REVIEW, table, "\n```\n4. Completed\n5. Completed\n```\n" + table), True),
            (lambda: self.edit(REVIEW, "\n1. **", "\n~~~text\n0. An example.\n~~~\n\n1. **"), True),
            # A list ends at a paragraph after a blank line, so the next list starts its own first level.
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n\nAnd one more:\n\n   3. **A rule"), True),
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n\nAnd one more:\n\n3. **A rule"), True),
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\n```\nx\n```\n   3. **A rule"), True),
            (lambda: self.edit(REVIEW, "(R-4). ", "(R-4).\n\n   1. The research lead posts it.\n   2. No one else does.\n"), True),
            # A line that continues an item's paragraph keeps the list open, so an item under it is nested.
            (lambda: self.edit(REVIEW, "\n3. **A rule", "\nAnd one more:\n\n   3. **A rule"), False),
            # An unclosed fence hides everything after it, so the count is not three.
            (lambda: self.edit(REVIEW, "\n1. **", "\n~~~\n1. **"), False),
            (lambda: self.edit(REVIEW, table, "\n4. **A fourth.** Stated nowhere.\n" + table), False),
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
        # Items indented four spaces may be code, so the review is refused by name rather than counted.
        self.reset()
        each("\n{n}. **", "\n    {n}. **")()
        self.assertIn(f"{REVIEW}: a line indented four spaces or more",
                      failures(run_verify(self.folder).stdout, "markdown"))

    def test_any_character_in_a_quoted_line_is_reported(self) -> None:
        """The output is UTF-8 wherever it goes, so a quoted line with any character cannot stop the report."""
        self.edit(REVIEW, "with three conditions:", "with " + chr(0x2462) + " conditions:")
        result = run_verify(self.folder)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("**Recommend**, with " + chr(0x2462) + " conditions:", result.stdout)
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

    def test_an_approver_named_in_any_alphabet_or_with_an_apostrophe(self) -> None:
        """A name such as O'Neil or José is read; the owner, the trace, and the signer must still agree."""
        def given(who: str):
            def change(d):
                for approval in d["approvals"]:
                    if approval["id"].startswith(("ES-", "PR-")):
                        approval["given_by"] = who
            return change
        decomposed = unicodedata.normalize("NFD", "José")
        # (owner and trace, signer): a name is compared in one Unicode form, and given as the record writes it.
        for who, signer in (("O'Neil", "O'Neil"), ("José", "José"), ("Mary-Kate O’Brien", "Mary-Kate O’Brien"),
                            ("José", decomposed), ("Jean van", "Jean van"),
                            # Vowel signs and other marks of any script: सीमा in Devanagari, عَلِيّ in Arabic.
                            ("\u0938\u0940\u092e\u093e", "\u0938\u0940\u092e\u093e"),
                            ("\u0639\u064e\u0644\u0650\u064a\u0651", "\u0639\u064e\u0644\u0650\u064a\u0651")):
            with self.subTest(who=who, signer=signer):
                self.reset()
                self.edit_json("3-execution-spec.json", lambda d: d.update(owner=who))
                self.edit_json("trace.json", given(who))
                self.edit(REVIEW, "The research lead approved", f"The {signer} approved")
                self.assertPasses()
                result = run_verify(self.folder, "--changed", "R-2")
                self.assertIn(f'    PR-BRIEF-001 ({REVIEW}), given by "{signer}" on 2026-11-17\n', result.stdout)
        # A name is written in letters: a numeral such as ² or Ⅱ, or a sign such as + or a full stop, is not a letter,
        # so the sentence cannot be read.
        for who in ("Alice²", "Alice" + chr(0x2161), "Alice+Bob", "Dr. Alice", chr(0x301) + "Alice"):
            with self.subTest(who=who):
                self.reset()
                self.edit_json("3-execution-spec.json", lambda d: d.update(owner=who))
                self.edit_json("trace.json", given(who))
                self.edit(REVIEW, "The research lead approved", f"The {who} approved")
                self.assertFailsOn("trace")
                self.assertIn("does not open with who approved the change", run_verify(self.folder).stdout)
        # Markdown shows a run of spaces as one, so the review's "Jean   van" is quoted as "Jean van"; the trace may
        # write the same name in another case and spacing.
        self.reset()
        self.edit_json("3-execution-spec.json", lambda d: d.update(owner="Jean van"))
        self.edit_json("trace.json", given("JEAN  VAN"))
        self.edit(REVIEW, "The research lead approved", "The Jean   van approved")
        self.assertPasses()
        self.assertIn(f'    PR-BRIEF-001 ({REVIEW}), given by "Jean van" on 2026-11-17\n',
                      run_verify(self.folder, "--changed", "R-2").stdout)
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
                                               ("model  \n  build-7", "model build-7", False),
                                               ("model\nbuild-7", "model\nbuild-7", False),
                                               ("model build-7", "model build-7", True)):
            with self.subTest(suite_value=suite_value, run_value=run_value):
                self.reset()
                self.edit("3-test-cases.md", "`example-model-2026-10-01`", f"`{suite_value}`")
                self.edit_json("evidence/trials.json", lambda d: [r["versions"].update(model=run_value) for r in d["runs"]])
                if passes:
                    self.assertPasses()
                    continue
                self.assertFailsOn("trials")
                self.assertIn("a version held fixed breaks across lines", run_verify(self.folder).stdout)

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
