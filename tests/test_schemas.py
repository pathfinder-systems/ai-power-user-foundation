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
        self.assertEqual(finding_ids, {"F-001", "F-002", "F-003", "F-004"})
        self.assertEqual(len(record["proposed_changes"]), 4)
        linked = set()
        for change in record["proposed_changes"]:
            self.assertTrue(change["finding_ids"], change["id"])
            self.assertTrue(set(change["finding_ids"]) <= finding_ids, change["id"])
            linked |= set(change["finding_ids"])
        self.assertEqual(linked, finding_ids)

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


# The template's conversion rules: a vertical bar in a table cell is written \|,
# a line break in any value is written <br>, an empty list is "none", and an
# absent optional field is "n/a". What those rules cannot carry is refused,
# never changed, and the error names the field: the text "<br>" in any value,
# a text section (Objective, Independent reviewer) that is exactly "n/a", a
# value that starts or ends with a space or tab, which Markdown does not keep,
# and a line break other than LF, such as CR in CRLF.

# Characters that end a line when the Markdown is read back, other than LF.
OTHER_BREAKS = re.compile("[\r\x0b\x0c\x1c-\x1e\x85\u2028\u2029]")


class Unconvertible(ValueError):
    pass


def encode(value: str, field: str, cell: bool = False) -> str:
    if "<br>" in value:
        raise Unconvertible(f"{field}: the text <br> stands for a line break and cannot be stored as itself")
    if value != value.strip(" \t"):
        raise Unconvertible(f"{field}: starts or ends with a space or tab, which Markdown does not keep")
    other = OTHER_BREAKS.search(value)
    if other:
        raise Unconvertible(f"{field}: holds U+{ord(other.group()):04X}, a line break other than LF, "
                            "which the Markdown form does not keep")
    value = value.replace("\n", "<br>")
    return value.replace("|", "\\|") if cell else value


def decode(value: str, cell: bool = False) -> str:
    value = value.replace("\\|", "|") if cell else value
    return value.replace("<br>", "\n")


def cells(row: str) -> list[str]:
    """Split a table row on bars that are not escaped."""
    inner = row.strip()[1:-1]
    return [decode(cell.strip(), cell=True) for cell in re.split(r"(?<!\\)\|", inner)]


def to_markdown(record: dict) -> str:
    lines = ["# Task Contract", "", "| Field | Value |", "|---|---|"]
    for field, label in TABLE_FIELDS.items():
        value = record[field]
        lines.append(f"| {label} | {encode(value.capitalize() if field in ('lane', 'risk') else value, field, cell=True)} |")
    for field, heading in TEXT_SECTIONS.items():
        if record.get(field) == "n/a":
            raise Unconvertible(f"{field}: is exactly n/a, which stands for an absent field")
        value = record.get(field, "n/a")
        if field == "required_return":
            value = RETURNS[value]
        lines += ["", f"## {heading}", "", encode(value, field)]
    for field, heading in LIST_SECTIONS.items():
        items = record.get(field, [])
        lines += ["", f"## {heading}", ""] + ([f"- {encode(item, f'{field}[{i}]')}" for i, item in enumerate(items)] or ["none"])
    lines += ["", f"## {TABLE_SECTION[1]}", "", "| Subject | Location | Authority |", "|---|---|---|"]
    lines += [
        "| " + " | ".join(encode(s[key], f"{TABLE_SECTION[0]}[{i}].{key}", cell=True)
                         for key in ("subject", "location", "authority")) + " |"
        for i, s in enumerate(record[TABLE_SECTION[0]])
    ]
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
            if line.startswith("|") and not re.fullmatch(r"\|[\s|:-]+\|", line):
                label, value = cells(line)
                if label != "Field":
                    table[label] = value
        elif line.strip():
            sections[current].append(line.strip())
    record = {"schema_version": "2.0"}
    for field, label in TABLE_FIELDS.items():
        value = table[label]
        record[field] = value.lower() if field in ("lane", "risk") else value
    for field, heading in TEXT_SECTIONS.items():
        value = decode(" ".join(sections[heading]))
        if field == "required_return":
            value = {v: k for k, v in RETURNS.items()}[value]
        if value != "n/a":
            record[field] = value
    for field, heading in LIST_SECTIONS.items():
        record[field] = [decode(line[2:]) for line in sections[heading] if line.startswith("- ")]
    rows = [line for line in sections[TABLE_SECTION[1]] if line.startswith("|")][2:]
    record[TABLE_SECTION[0]] = [dict(zip(("subject", "location", "authority"), cells(row))) for row in rows]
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

    def test_delimiters_line_breaks_and_absent_fields_survive(self) -> None:
        original = example("task", "review_only_contract.valid.json")
        original["owner"] = "Data | Platform team"
        original["objective"] = "Review the export.\nReport every gap."
        original["known_facts"] = ["Dates are UTC | local", "Two lines:\nfirst, then second"]
        original["allowed_network"] = []
        original["source_of_truth"][0]["subject"] = "Date | timezone"
        original["source_of_truth"][0]["authority"] = "Canonical\nuntil replaced"
        original.pop("independent_reviewer", None)
        restored = from_markdown(to_markdown(original))
        self.assertEqual(restored, original)

    def test_reserved_values_are_refused_not_changed(self) -> None:
        for field, value in (
            ("objective", "Keep the tag <br> literally."),
            ("objective", "First line.\nKeep the tag <br> literally."),
            ("owner", "Team <br> B"),
            ("independent_reviewer", "n/a"),
            ("objective", "n/a"),
            ("objective", "  Review the export.  "),
            ("owner", "Ops lead "),
            ("objective", "First line.\r\nSecond line."),
            ("objective", "First line.\rSecond line."),
            ("owner", "Ops\u2028lead"),
            ("independent_reviewer", "Second\x85analyst"),
        ):
            with self.subTest(field=field, value=value):
                record = example("task", "review_only_contract.valid.json")
                record[field] = value
                with self.assertRaises(Unconvertible) as refused:
                    to_markdown(record)
                self.assertTrue(str(refused.exception).startswith(f"{field}:"), refused.exception)
        for path, change in (("known_facts[1]", lambda r: r["known_facts"].extend(["a", "b<br>c"])),
                             ("source_of_truth[0].location", lambda r: r["source_of_truth"][0].update(location=" x")),
                             ("known_facts[0]", lambda r: r["known_facts"].append("a\r\nb")),
                             ("source_of_truth[0].authority",
                              lambda r: r["source_of_truth"][0].update(authority="Canonical\u2029until replaced"))):
            with self.subTest(field=path):
                record = example("task", "review_only_contract.valid.json")
                record["known_facts"] = []
                change(record)
                with self.assertRaises(Unconvertible) as refused:
                    to_markdown(record)
                self.assertTrue(str(refused.exception).startswith(f"{path}:"), refused.exception)
        template = (HANDBOOK / "templates" / "TASK_CONTRACT.md").read_text(encoding="utf-8")
        self.assertIn("refuse", template)

    def test_every_line_break_other_than_lf_is_refused(self) -> None:
        """Each break the Markdown form would not keep, in a field, a list item, and a table cell; LF is kept."""
        breaks = [chr(13) + chr(10)] + [chr(c) for c in (0x0D, 0x0B, 0x0C, 0x1C, 0x1D, 0x1E, 0x85, 0x2028, 0x2029)]
        places = (
            ("owner", lambda r, v: r.update(owner=v)),
            ("objective", lambda r, v: r.update(objective=v)),
            ("known_facts[0]", lambda r, v: r.update(known_facts=[v])),
            ("source_of_truth[0].subject", lambda r, v: r["source_of_truth"][0].update(subject=v)),
        )
        for path, put in places:
            for separator in breaks:
                with self.subTest(field=path, separator=" ".join(f"U+{ord(c):04X}" for c in separator)):
                    record = example("task", "review_only_contract.valid.json")
                    put(record, "first" + separator + "second")
                    with self.assertRaises(Unconvertible) as refused:
                        to_markdown(record)
                    self.assertTrue(str(refused.exception).startswith(f"{path}:"), refused.exception)
            with self.subTest(field=path, separator="LF"):
                record = example("task", "review_only_contract.valid.json")
                put(record, "first" + chr(10) + "second")
                self.assertEqual(from_markdown(to_markdown(record)), record)

    def test_n_a_is_a_value_outside_the_text_sections(self) -> None:
        """Only Objective and Independent reviewer use n/a for an absent field; elsewhere it is kept as written."""
        original = example("task", "review_only_contract.valid.json")
        original["owner"] = "n/a"
        original["known_facts"] = ["n/a"]
        original["source_of_truth"][0]["location"] = "n/a"
        self.assertEqual(from_markdown(to_markdown(original)), original)


if __name__ == "__main__":
    unittest.main()
