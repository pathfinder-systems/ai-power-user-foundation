"""Tests for the four JSON schemas, their examples, and the task contract round trip.

Needs the jsonschema package; the tests are skipped without it.
Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:  # pragma: no cover - depends on the environment
    Draft202012Validator = None

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = {
    "delegation": ROOT / "01-agent-readiness-knowledge-elicitation-toolkit" / "schemas" / "DELEGATION_SPEC_SCHEMA.json",
    "audit": ROOT / "02-reliable-ai-workspace-toolkit" / "schemas" / "AUDIT_RESULT_SCHEMA.json",
    "execution": ROOT / "03-autonomous-agent-specification-evaluation-toolkit" / "schemas" / "EXECUTION_SPEC_SCHEMA.json",
    "task": ROOT / "04-ai-assisted-systems-engineering-handbook" / "schemas" / "TASK_CONTRACT_SCHEMA.json",
}
HANDBOOK = ROOT / "04-ai-assisted-systems-engineering-handbook"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def example(kind: str, name: str) -> dict:
    return load(SCHEMAS[kind].parent / "examples" / name)


@unittest.skipIf(Draft202012Validator is None, "jsonschema is not installed")
class SchemaTests(unittest.TestCase):
    def validator(self, kind: str):
        schema = load(SCHEMAS[kind])
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema, format_checker=FormatChecker())

    def assertValid(self, kind: str, record: dict) -> None:
        errors = [e.message for e in self.validator(kind).iter_errors(record)]
        self.assertEqual(errors, [])

    def assertInvalid(self, kind: str, record: dict) -> None:
        self.assertTrue(list(self.validator(kind).iter_errors(record)), "record should fail validation")

    def test_every_shipped_example_matches_its_name(self) -> None:
        for kind, schema_path in SCHEMAS.items():
            examples = sorted((schema_path.parent / "examples").glob("*.json"))
            self.assertTrue(any(p.name.endswith(".valid.json") for p in examples), kind)
            self.assertTrue(any(p.name.endswith(".invalid.json") for p in examples), kind)
            for path in examples:
                with self.subTest(example=path.name):
                    if path.name.endswith(".valid.json"):
                        self.assertValid(kind, load(path))
                    else:
                        self.assertInvalid(kind, load(path))

    # Toolkit 01: stricter as the stage gives more autonomy.

    def test_delegation_draft_may_be_incomplete(self) -> None:
        draft = example("delegation", "empty_expanded_autonomy.invalid.json")
        draft["status"] = "draft"
        self.assertValid("delegation", draft)

    def test_delegation_blank_id_fails_even_as_draft(self) -> None:
        record = example("delegation", "research_brief_spec.valid.json")
        record["status"] = "draft"
        record["spec_id"] = "  "
        self.assertInvalid("delegation", record)

    def test_delegation_stage_rules(self) -> None:
        base = example("delegation", "research_brief_spec.valid.json")
        bounded = copy.deepcopy(base)
        bounded["deployment_stage"] = "bounded_autonomy"
        self.assertValid("delegation", bounded)
        bounded["permissions"]["prohibited"] = []
        self.assertInvalid("delegation", bounded)
        with_approval = copy.deepcopy(base)
        with_approval["deployment_stage"] = "execute_with_approval"
        with_approval["permissions"]["approval_required"] = []
        self.assertInvalid("delegation", with_approval)
        no_risk = copy.deepcopy(base)
        no_risk["deployment_stage"] = "execute_with_approval"
        del no_risk["risk"]
        self.assertInvalid("delegation", no_risk)

    # Toolkit 02: a clean audit is fine; an empty one is not.

    def test_audit_with_no_findings_but_real_scope_passes(self) -> None:
        record = example("audit", "sample_audit.valid.json")
        record["findings"], record["proposed_changes"] = [], []
        self.assertValid("audit", record)

    def test_audit_finding_needs_evidence(self) -> None:
        record = example("audit", "sample_audit.valid.json")
        record["findings"][0]["evidence"] = []
        self.assertInvalid("audit", record)

    def test_audit_cannot_claim_changes(self) -> None:
        record = example("audit", "sample_audit.valid.json")
        record["changes_made"] = True
        self.assertInvalid("audit", record)

    def test_audit_ids_link_up(self) -> None:
        record = example("audit", "sample_audit.valid.json")
        finding_ids = {f["id"] for f in record["findings"]}
        for change in record["proposed_changes"]:
            self.assertTrue(set(change["finding_ids"]) <= finding_ids, change["id"])

    # Toolkit 03: drafts are lenient; approved high-risk specs are not.

    def test_execution_draft_may_be_incomplete(self) -> None:
        draft = example("execution", "empty_critical_spec.invalid.json")
        draft["status"] = "draft"
        draft["execution_controls"] = {key: [] for key in draft["execution_controls"]}
        self.assertValid("execution", draft)

    def test_execution_approved_needs_reviewer(self) -> None:
        record = example("execution", "research_project_spec.valid.json")
        del record["reviewer"]
        self.assertInvalid("execution", record)

    def test_execution_high_risk_needs_rollback_criteria(self) -> None:
        record = example("execution", "research_project_spec.valid.json")
        record["deployment"]["rollback_criteria"] = []
        self.assertInvalid("execution", record)
        record["risk"] = "low"
        self.assertValid("execution", record)

    # Toolkit 04: version 2.0 carries authorization.

    def test_task_contract_version_1_record_fails(self) -> None:
        record = example("task", "review_only_contract.valid.json")
        del record["schema_version"]
        self.assertInvalid("task", record)

    def test_task_contract_promote_needs_reviewer_and_approvals(self) -> None:
        record = example("task", "review_only_contract.valid.json")
        record["lane"] = "promote"
        record["required_return"] = "completion_packet"
        self.assertValid("task", record)
        without_reviewer = copy.deepcopy(record)
        del without_reviewer["independent_reviewer"]
        self.assertInvalid("task", without_reviewer)
        without_approvals = copy.deepcopy(record)
        without_approvals["approval_required"] = []
        self.assertInvalid("task", without_approvals)

    def test_task_contract_rejects_unknown_return(self) -> None:
        record = example("task", "review_only_contract.valid.json")
        record["required_return"] = "prototype_only_packet"
        self.assertInvalid("task", record)


# The task contract's JSON fields and the Markdown template's sections.
TABLE_FIELDS = {"task_id": "Task ID", "lane": "Lane", "owner": "Owner", "risk": "Risk"}
TEXT_SECTIONS = {
    "objective": "Objective",
    "independent_reviewer": "Independent reviewer",
    "required_return": "Required return",
}
LIST_SECTIONS = {
    "allowed_scope": "Allowed scope",
    "out_of_scope": "Out of scope / do not change",
    "allowed_network": "Allowed network",
    "known_facts": "Known facts",
    "unknowns": "Unknowns requiring inspection",
    "risk_notes": "Risks",
    "approval_required": "Approval required",
    "stop_conditions": "Stop conditions",
    "failure_recovery": "Failure and recovery",
    "validation": "Validation",
    "acceptance_criteria": "Acceptance criteria",
}
TABLE_SECTION = ("source_of_truth", "Source-of-truth artifacts")
RETURNS = {"completion_packet": "Completion packet", "review_packet": "Review packet"}


def to_markdown(record: dict) -> str:
    lines = ["# Task Contract", "", "| Field | Value |", "|---|---|"]
    for field, label in TABLE_FIELDS.items():
        value = record[field]
        lines.append(f"| {label} | {value.capitalize() if field in ('lane', 'risk') else value} |")
    for field, heading in TEXT_SECTIONS.items():
        value = record.get(field, "n/a")
        if field == "required_return":
            value = RETURNS[value]
        lines += ["", f"## {heading}", "", value]
    for field, heading in LIST_SECTIONS.items():
        items = record.get(field, [])
        lines += ["", f"## {heading}", ""] + ([f"- {item}" for item in items] or ["none"])
    lines += ["", f"## {TABLE_SECTION[1]}", "", "| Subject | Location | Authority |", "|---|---|---|"]
    lines += [f"| {s['subject']} | {s['location']} | {s['authority']} |" for s in record[TABLE_SECTION[0]]]
    return "\n".join(lines) + "\n"


def from_markdown(text: str) -> dict:
    sections: dict[str, list[str]] = {}
    current = None
    table: dict[str, str] = {}
    for line in text.splitlines():
        heading = re.match(r"^## (.+)$", line)
        if heading:
            current = heading.group(1).strip()
            sections[current] = []
        elif current is None:
            row = re.match(r"^\| ([^|]+?) \| ([^|]*?) \|$", line)
            if row and row.group(1) not in ("Field", "---"):
                table[row.group(1)] = row.group(2)
        elif line.strip():
            sections[current].append(line.strip())
    record = {"schema_version": "2.0"}
    for field, label in TABLE_FIELDS.items():
        value = table[label]
        record[field] = value.lower() if field in ("lane", "risk") else value
    for field, heading in TEXT_SECTIONS.items():
        value = " ".join(sections[heading])
        if field == "required_return":
            value = {v: k for k, v in RETURNS.items()}[value]
        if value != "n/a":
            record[field] = value
    for field, heading in LIST_SECTIONS.items():
        items = [line[2:] for line in sections[heading] if line.startswith("- ")]
        record[field] = items
    rows = [line for line in sections[TABLE_SECTION[1]] if line.startswith("|")][2:]
    record[TABLE_SECTION[0]] = [
        dict(zip(("subject", "location", "authority"), [cell.strip() for cell in row.strip("|").split("|")]))
        for row in rows
    ]
    return record


class TaskContractRoundTripTests(unittest.TestCase):
    def test_template_and_schema_have_the_same_fields(self) -> None:
        schema = load(SCHEMAS["task"])
        mapped = set(TABLE_FIELDS) | set(TEXT_SECTIONS) | set(LIST_SECTIONS) | {TABLE_SECTION[0], "schema_version"}
        self.assertEqual(set(schema["properties"]), mapped)
        template = (HANDBOOK / "templates" / "TASK_CONTRACT.md").read_text(encoding="utf-8")
        headings = set(re.findall(r"^## (.+)$", template, re.MULTILINE))
        expected = set(TEXT_SECTIONS.values()) | set(LIST_SECTIONS.values()) | {TABLE_SECTION[1]}
        self.assertEqual(headings, expected)
        for label in TABLE_FIELDS.values():
            self.assertIn(f"| {label} |", template)

    def test_review_only_order_survives_json_to_markdown_and_back(self) -> None:
        original = example("task", "review_only_contract.valid.json")
        markdown = to_markdown(original)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "contract.md"
            path.write_text(markdown, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(HANDBOOK / "tools" / "template_check.py"), str(path), "--complete"],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertEqual(result.returncode, 0, result.stdout)
        restored = from_markdown(markdown)
        self.assertEqual(restored, original)
        for field in ("out_of_scope", "approval_required", "stop_conditions"):
            self.assertTrue(restored[field], f"{field} must survive the round trip")
        self.assertEqual(restored["required_return"], "review_packet")
        if Draft202012Validator is not None:
            errors = list(Draft202012Validator(load(SCHEMAS["task"])).iter_errors(restored))
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
