"""Run the worked example's verify.py, and check that it fails when a link breaks.

Each broken-link test changes one thing in a copy of the example and expects
the matching check to fail, so a check that can never fail is caught here.
Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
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
CUTOFF = datetime(2026, 11, 1, tzinfo=timezone.utc)


def run_verify(folder: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(folder / "verify.py"), "--foundation", str(ROOT), *args],
        capture_output=True, text=True, encoding="utf-8",
    )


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

    def test_changed_lists_what_a_rule_change_reopens(self) -> None:
        result = run_verify(EXAMPLE, "--changed", "R-2")
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ("AC-2", "T-3", "I-04", "I-10", "I-11", "3-test-case-T-3.md", "PR-BRIEF-001"):
            self.assertIn(expected, result.stdout)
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

    def decide(self, published: str, kind: str = "primary") -> str:
        item = {"id": "X", "sources": [{"kind": kind, "url": "https://x.example/", "published": published}]}
        return self.checker.decide(item, CUTOFF)["decision"]

    def test_offsets_that_are_not_whole_hours(self) -> None:
        self.assertEqual(self.decide("2026-11-01T05:30:00+05:30"), "exclude")  # exactly the cutoff
        self.assertEqual(self.decide("2026-11-01T05:31:00+05:30"), "include")

    def test_one_second_after_the_cutoff(self) -> None:
        self.assertEqual(self.decide("2026-11-01T00:00:01Z"), "include")

    def test_ranges_for_timestamps_without_an_offset(self) -> None:
        self.assertEqual(self.decide("2026-10-30"), "exclude")
        self.assertEqual(self.decide("2026-11-01T12:00:00"), "escalate")
        self.assertEqual(self.decide("2026-11-01T14:01:00"), "include")
        self.assertEqual(self.decide("2026-10-31T12:00:00"), "exclude")

    def test_reporting_alone_is_escalated(self) -> None:
        self.assertEqual(self.decide("2026-11-05T09:00:00Z", kind="reporting"), "escalate")

    def test_unreadable_timestamp_is_never_guessed(self) -> None:
        with self.assertRaises(self.checker.TimestampError):
            self.decide("November 3")

    def test_cutoff_without_a_time_zone_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.json"
            path.write_text(json.dumps({"cutoff": "2026-11-01", "items": []}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(EXAMPLE / "check_items.py"), str(path)],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertEqual(result.returncode, 2)


class BrokenLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "worked-example"
        shutil.copytree(EXAMPLE, self.folder, ignore=shutil.ignore_patterns("__pycache__"))

    def tearDown(self) -> None:
        self.tmp.cleanup()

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
        self.edit("3-test-cases.md", "| I-07 | T-2 | exclude | exactly 2026-11-01T00:00:00Z is not after the cutoff |\n", "")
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
    def test_order_without_stop_conditions(self) -> None:
        self.edit_json("4-task-contract-002.json", lambda d: d.__setitem__("stop_conditions", []))
        self.assertFailsOn("schemas")


if __name__ == "__main__":
    unittest.main()
