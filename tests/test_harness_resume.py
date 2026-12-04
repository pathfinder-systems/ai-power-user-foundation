"""The harness guide's event-log example: its code, its log, and its table agree."""

import ast
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE = ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "LONG_RUNNING_AGENT_HARNESS.md"
TITLE = "## 6. Resume from one event log"


def section(text, title):
    start = text.index(title)
    end = text.find("\n## ", start + 1)
    return text[start:] if end == -1 else text[start:end]


class ResumeExampleTests(unittest.TestCase):
    def setUp(self):
        part = section(GUIDE.read_text(encoding="utf-8"), TITLE)
        blocks = dict(re.findall(r"```(\w+)\n(.*?)```", part, re.S))
        self.log = [line for line in blocks["jsonl"].splitlines() if line.strip()]
        namespace = {}
        exec(blocks["python"], namespace)
        self.resume = namespace["resume"]
        self.rows = []
        for line in part.splitlines():
            if not line.startswith("| ") or "`resume` returns" in line:
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            events = re.findall(r"`(\{.*?\})`", cells[0])
            expected = ast.literal_eval(re.search(r"`(.*)`", cells[1]).group(1))
            self.rows.append((events, expected))

    def event(self, **fields):
        return json.dumps(fields)

    def test_every_row_is_what_resume_returns(self):
        self.assertEqual(len(self.rows), 4)
        log = list(self.log)
        for events, expected in self.rows:
            log += events
            with self.subTest(after=log[-1]):
                self.assertEqual(self.resume(log), expected)

    def test_a_step_that_needs_approval_never_reads_as_ready_without_one(self):
        before_request = self.log[:5]
        self.assertEqual(self.resume(before_request), ("send", "request approval"))

    def test_a_denied_approval_stops_the_task(self):
        log = self.log + [self.event(seq=7, type="approval_denied", id="A-12", by="owner")]
        self.assertEqual(self.resume(log), ("send", "stopped: approval A-12 denied"))

    def test_a_new_request_replaces_an_approval_for_old_parameters(self):
        log = self.log + [
            self.event(seq=7, type="approval_given", id="A-12", by="owner"),
            self.event(seq=8, type="approval_requested", step="send", id="A-13",
                       params={"to": "team list", "body": "drafts/T-7-v2.md"}),
        ]
        self.assertEqual(self.resume(log), ("send", "waiting for approval A-13"))


if __name__ == "__main__":
    unittest.main()
