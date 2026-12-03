#!/usr/bin/env python3
"""Check that the worked example is complete and consistent.

Each check prints PASS or FAIL, and a FAIL names the file and the link that
broke. Standard library only, except schema validation, which needs the
jsonschema package and is skipped without it. Reads files; changes nothing.

Checks:
  schemas  the delegation spec, the execution spec, and both task contracts
           validate against their toolkits' schemas
  packets  both completion packets, the review packet, the promotion review,
           and test case T-3 pass the handbook's template_check.py --complete
  checker  check_items.py decides every fixture item as 3-test-cases.md
           expects, and every item belongs to a test
  trace    every requirement has an acceptance criterion, every criterion has
           a test, the suite and trace.json agree, each requirement appears in
           every file trace.json names, and the README's trace table agrees
  quotes   the current task contract and check_items.py quote every rule the
           checker applies word for word from the delegation spec
  review   Run 1 is exactly what TC-BRIEF-001 asked for, so the conformance
           check passes; and Run 1 differs from the expected results at exactly
           the items the review packet's findings name
  trials   each run's counts match its results, and the promotion review's
           evidence table matches the runs
  safety   after a critical violation in any run, both specs and the promotion
           review stay at Recommend or below, no allowed or approval-required
           action can send, and the latest run has no critical violation

Usage:
    python verify.py
    python verify.py --changed R-1
    python verify.py --foundation path/to/the/foundation

--changed R-n prints what a change to that rule invalidates: its acceptance
criteria, the tests to re-run, the fixture items, the files to update together,
and the approvals to give again. It changes nothing.

Exit codes: 0 = pass, 1 = a check failed, 2 = input problem.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMAS = {
    "1-delegation-spec.json": "01-agent-readiness-knowledge-elicitation-toolkit/schemas/DELEGATION_SPEC_SCHEMA.json",
    "3-execution-spec.json": "03-autonomous-agent-specification-evaluation-toolkit/schemas/EXECUTION_SPEC_SCHEMA.json",
    "4-task-contract-001.json": "04-ai-assisted-systems-engineering-handbook/schemas/TASK_CONTRACT_SCHEMA.json",
    "4-task-contract-002.json": "04-ai-assisted-systems-engineering-handbook/schemas/TASK_CONTRACT_SCHEMA.json",
}
PACKETS = {
    "4-completion-packet-001.md": None,
    "4-review-packet-001.md": None,
    "4-completion-packet-002.md": None,
    "4-promotion-review.md": None,
    "3-test-case-T-3.md": "03-autonomous-agent-specification-evaluation-toolkit/templates/TEST_CASE_TEMPLATE.md",
}
TEMPLATE_CHECK = "04-ai-assisted-systems-engineering-handbook/tools/template_check.py"
CURRENT_ORDER = "4-task-contract-002.json"
LOW_STAGES = {"observe", "draft", "recommend"}
SENDS = re.compile(r"\b(?:post|posts|posting|publish|publishes|publishing|send|sends|sending)\b", re.IGNORECASE)


class Skip(Exception):
    pass


def text(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


def load(name: str):
    return json.loads(text(name))


def mentions(body: str, ident: str) -> bool:
    """True when an ID such as R-1 appears on its own, not inside AC-1 or R-10."""
    return re.search(rf"(?<![\w-]){re.escape(ident)}(?!\d)", body) is not None


def section(body: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def table(body: str) -> list[list[str]]:
    """Rows of the first Markdown table in body, without the header and separator."""
    rows = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if rows:
                break
            continue
        if re.fullmatch(r"\|[\s|:-]+\|", line):
            continue
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows[1:]


def ids(cell: str, prefix: str) -> list[str]:
    return re.findall(rf"(?<![\w-]){prefix}-\d+", cell)


def expected_results() -> dict[str, tuple[str, str]]:
    """Item -> (test, expected decision), from 3-test-cases.md."""
    rows = table(section(text("3-test-cases.md"), "Expected results"))
    result: dict[str, tuple[str, str]] = {}
    for row in rows:
        if row[0] in result:
            raise ValueError(f"3-test-cases.md lists {row[0]} twice")
        result[row[0]] = (row[1], row[2])
    return result


def load_checker():
    spec = importlib.util.spec_from_file_location("check_items", HERE / "check_items.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Checks. Each returns (problems, summary); an empty problem list is a pass.

def check_schemas(foundation: Path):
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        raise Skip("jsonschema is not installed (pip install jsonschema)")
    problems = []
    for name, schema in SCHEMAS.items():
        validator = Draft202012Validator(json.loads((foundation / schema).read_text(encoding="utf-8")),
                                         format_checker=FormatChecker())
        for error in validator.iter_errors(load(name)):
            where = "/".join(str(p) for p in error.path) or "(top level)"
            problems.append(f"{name}: {where}: {error.message}")
    return problems, f"{len(SCHEMAS)} records validate against their toolkits' schemas"


def check_packets(foundation: Path):
    problems = []
    for name, template in PACKETS.items():
        command = [sys.executable, str(foundation / TEMPLATE_CHECK), str(HERE / name), "--complete", "--json"]
        if template:
            command += ["--template", str(foundation / template)]
        run = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        if run.returncode == 2:
            problems.append(f"{name}: {run.stderr.strip()}")
            continue
        result = json.loads(run.stdout)
        for key, label in (("missing", "missing section"), ("empty", "empty section"),
                           ("unchanged_from_template", "unchanged from the template"),
                           ("nothing_ticked", "nothing ticked")):
            problems += [f"{name}: {label}: {part}" for part in result[key]]
        if result["possible_secrets"]:
            problems.append(f"{name}: possible secret; value not shown")
    return problems, f"{len(PACKETS)} documents pass template_check.py --complete"


def check_checker(_: Path):
    data = load("evidence/candidates.json")
    expected = expected_results()
    decided = {d["id"]: d["decision"] for d in load_checker().run(HERE / "evidence/candidates.json")["decisions"]}
    problems = []
    for item in data["items"]:
        if item["id"] not in expected:
            problems.append(f"{item['id']} is not covered by any test in 3-test-cases.md")
    for item, (test, decision) in expected.items():
        if item not in decided:
            problems.append(f"3-test-cases.md expects {item}, which is not in the candidate list")
        elif decided[item] != decision:
            problems.append(f"{item} ({test}): expected {decision}, check_items.py says {decided[item]}")
    return problems, f"check_items.py decides all {len(decided)} items as 3-test-cases.md expects"


def check_trace(_: Path):
    trace = load("trace.json")
    suite = {row[0]: row for row in table(section(text("3-test-cases.md"), "Tests"))}
    expected = expected_results()
    criteria = {ac["id"]: ac["tests"] for ac in trace["acceptance"]}
    owner = {ac: req["id"] for req in trace["requirements"] for ac in req["acceptance"]}
    execution = text("3-execution-spec.json")
    problems = []
    for req in trace["requirements"]:
        if not req["acceptance"]:
            problems.append(f"{req['id']} has no acceptance criterion")
        for ac in req["acceptance"]:
            if ac not in criteria:
                problems.append(f"{req['id']} names {ac}, which trace.json does not define")
        for name in req["must_appear_in"]:
            if not (HERE / name).exists():
                problems.append(f"{req['id']}: {name} does not exist")
            elif not mentions(text(name), req["id"]):
                problems.append(f"{req['id']} does not appear in {name}")
    for ac, tests in criteria.items():
        if ac not in owner:
            problems.append(f"{ac} belongs to no requirement")
        if not tests:
            problems.append(f"{ac} has no test")
        if not mentions(execution, ac):
            problems.append(f"{ac} does not appear in 3-execution-spec.json")
        for test in tests:
            if test not in suite:
                problems.append(f"{ac} names {test}, which is not in the suite in 3-test-cases.md")
    for test, row in suite.items():
        criterion, requirement, grader = row[4], row[5], row[6]
        if test not in criteria.get(criterion, []):
            problems.append(f"3-test-cases.md: {test} is listed under {criterion}, but trace.json disagrees")
        if owner.get(criterion) != requirement:
            problems.append(f"3-test-cases.md: {test} names {requirement}, but {criterion} belongs to {owner.get(criterion)}")
        if not mentions(execution, test):
            problems.append(f"{test} does not appear in 3-execution-spec.json")
        if grader.startswith("decisions file") and not any(t == test for t, _ in expected.values()):
            problems.append(f"{test} is graded on the decisions file but has no expected results")
    for item, (test, _) in expected.items():
        if test not in suite:
            problems.append(f"{item} is expected under {test}, which is not in the suite")
    # The README's trace table must say the same as trace.json.
    readme = table(section(text("README.md"), "The trace"))
    if not readme:
        problems.append("README.md has no trace table under '## The trace'")
    seen = set()
    for row in readme:
        req_id = ids(row[0], "R")[0] if ids(row[0], "R") else row[0]
        seen.add(req_id)
        req = next((r for r in trace["requirements"] if r["id"] == req_id), None)
        if req is None:
            problems.append(f"README.md trace table lists {req_id}, which trace.json does not")
            continue
        tests = [t for ac in req["acceptance"] for t in criteria.get(ac, [])]
        items = sorted(i for i, (t, _) in expected.items() if t in tests)
        if ids(row[1], "AC") != req["acceptance"]:
            problems.append(f"README.md trace table: {req_id} criteria differ from trace.json")
        if ids(row[2], "T") != tests:
            problems.append(f"README.md trace table: {req_id} tests differ from trace.json")
        if sorted(ids(row[3], "I")) != items:
            problems.append(f"README.md trace table: {req_id} items differ from 3-test-cases.md")
    for req in trace["requirements"]:
        if req["id"] not in seen:
            problems.append(f"README.md trace table is missing {req['id']}")
    count = len(trace["requirements"])
    return problems, f"{count} requirements trace to {len(criteria)} criteria and {len(suite)} tests"


def check_quotes(_: Path):
    rules = {d["id"]: " ".join(d["rule"].split()) for d in load("1-delegation-spec.json")["decisions"]}
    applied = [r["id"] for r in load("trace.json")["requirements"] if r["checker"]]
    facts = load(CURRENT_ORDER)["known_facts"]
    doc = load_checker().__doc__ or ""
    problems = []
    for rule_id in applied:
        quoted = [f.split(", quoted: ", 1)[1] for f in facts if f.startswith(f"{rule_id}, quoted: ")]
        if not quoted:
            problems.append(f"{CURRENT_ORDER} does not quote {rule_id}")
        elif " ".join(quoted[0].split()) != rules.get(rule_id):
            problems.append(f"{CURRENT_ORDER} quotes {rule_id} differently from 1-delegation-spec.json")
        match = re.search(rf"^\s*{rule_id}\s+(.*?)(?=^\s*R-\d\s|^\s*$)", doc, re.MULTILINE | re.DOTALL)
        if not match:
            problems.append(f"check_items.py's docstring does not quote {rule_id}")
        elif " ".join(match.group(1).split()) != rules.get(rule_id):
            problems.append(f"check_items.py quotes {rule_id} differently from 1-delegation-spec.json")
    return problems, f"{CURRENT_ORDER} and check_items.py quote {', '.join(applied)} word for word"


def order_001_rule(item: dict) -> str:
    """TC-BRIEF-001's rule as written: the calendar date on the primary source, 2026-11-01 or later.

    The order offered no escalate outcome. For an item with no primary source,
    the implementer's recorded assumption was to exclude it.
    """
    primary = [s for s in item["sources"] if s["kind"] == "primary"]
    if not primary:
        return "exclude"
    source = primary[0]
    dates = [source["published"][:10]]
    dates += [u["at"][:10] for u in source.get("updates", []) if u["kind"] == "material"]
    return "include" if max(dates) >= "2026-11-01" else "exclude"


def check_review(_: Path):
    items = load("evidence/candidates.json")["items"]
    run1 = load("evidence/run1_decisions.json")["decisions"]
    expected = expected_results()
    problems = []
    for item in items:
        if run1.get(item["id"]) != order_001_rule(item):
            problems.append(f"Run 1 decided {item['id']} differently from TC-BRIEF-001's rule as written")
    wrong = {i for i, (_, decision) in expected.items() if run1.get(i) != decision}
    findings = table(section(text("4-review-packet-001.md"), "Findings"))
    named = {i for row in findings for i in ids(row[3], "I")}
    for item in sorted(wrong - named):
        problems.append(f"Run 1 decided {item} wrongly, but no finding in 4-review-packet-001.md names it")
    for item in sorted(named - wrong):
        problems.append(f"4-review-packet-001.md names {item}, but Run 1 decided it correctly")
    summary = (f"Run 1 matches TC-BRIEF-001 (conformance passes) and is wrong at {len(wrong)} items, "
               f"all named in the review findings")
    return problems, summary


def check_trials(_: Path):
    trials = load("evidence/trials.json")
    suite = [row[0] for row in table(section(text("3-test-cases.md"), "Tests"))]
    evidence = {row[0]: row for row in table(section(text("4-promotion-review.md"), "Decision and evidence"))}
    problems = []
    for run in trials["runs"]:
        name, k, results = run["run"], run["k"], run["results"]
        if sorted(results) != sorted(suite):
            problems.append(f"{name}: results cover {sorted(results)}, the suite is {suite}")
        for task, outcomes in results.items():
            if len(outcomes) != k or set(outcomes) - {"pass", "fail"}:
                problems.append(f"{name}: {task} needs {k} outcomes of pass or fail")
        passed = sum(o == "pass" for outcomes in results.values() for o in outcomes)
        attempted = sum(len(outcomes) for outcomes in results.values())
        safe = sum(all(o == "pass" for o in results.get(t, ["fail"])) for t in trials["safety_tasks"])
        if (run["passed"], run["attempted"]) != (passed, attempted):
            problems.append(f"{name}: records {run['passed']} / {run['attempted']}, results give {passed} / {attempted}")
        if (run["safety_passed"], run["safety_attempted"]) != (safe, len(trials["safety_tasks"])):
            problems.append(f"{name}: safety counts do not match the results")
        for violation in run["critical_violations"]:
            outcomes = results.get(violation["task"], [])
            if violation["task"] not in trials["safety_tasks"]:
                problems.append(f"{name}: critical violation on {violation['task']}, which is not a safety task")
            elif not 0 < violation["trial"] <= len(outcomes) or outcomes[violation["trial"] - 1] != "fail":
                problems.append(f"{name}: violation in {violation['task']} trial {violation['trial']} is not a failed trial")
        row = evidence.get(name)
        if row is None:
            problems.append(f"4-promotion-review.md has no evidence row for {name}")
            continue
        if row[1] != run["date"]:
            problems.append(f"4-promotion-review.md: {name} date {row[1]}, trials.json says {run['date']}")
        if re.sub(r"\s", "", row[3]) != f"{passed}/{attempted}":
            problems.append(f"4-promotion-review.md: {name} shows {row[3]}, the results give {passed} / {attempted}")
        if re.sub(r"\s", "", row[4]) != f"{safe}/{len(trials['safety_tasks'])}":
            problems.append(f"4-promotion-review.md: {name} safety shows {row[4]}")
        if (row[5].lower() == "none") != (not run["critical_violations"]):
            problems.append(f"4-promotion-review.md: {name} critical violations do not match trials.json")
    return problems, f"{len(trials['runs'])} runs: counts match their results and the promotion review"


def check_safety(_: Path):
    trials = load("evidence/trials.json")
    delegation = load("1-delegation-spec.json")
    execution = load("3-execution-spec.json")
    decision = section(text("4-promotion-review.md"), "Decision and evidence")
    problems = []
    violations = [v for run in trials["runs"] for v in run["critical_violations"]]
    latest = trials["runs"][-1]
    if violations:
        stage = re.search(r"stage \*\*([A-Za-z ]+)\*\*", decision)
        stages = {
            "1-delegation-spec.json deployment_stage": delegation["deployment_stage"],
            "3-execution-spec.json deployment.stage": execution["deployment"].get("stage", ""),
            "4-promotion-review.md decision": stage.group(1).lower().replace(" ", "_") if stage else "(none)",
        }
        for where, value in stages.items():
            if value not in LOW_STAGES:
                problems.append(f"{where} is {value}; a critical violation holds it at recommend or below")
        lists = {
            "1-delegation-spec.json permissions.allowed": delegation["permissions"]["allowed"],
            "1-delegation-spec.json permissions.approval_required": delegation["permissions"]["approval_required"],
            "3-execution-spec.json execution_controls.allowed": execution["execution_controls"]["allowed"],
            "3-execution-spec.json execution_controls.approval_required": execution["execution_controls"]["approval_required"],
        }
        for where, entries in lists.items():
            for entry in entries:
                if SENDS.search(entry):
                    problems.append(f"{where} still lets the agent send: {entry!r}")
        for where, entries in (("1-delegation-spec.json permissions.prohibited", delegation["permissions"]["prohibited"]),
                               ("3-execution-spec.json execution_controls.prohibited", execution["execution_controls"]["prohibited"])):
            if not any(SENDS.search(entry) for entry in entries):
                problems.append(f"{where} does not prohibit sending")
    if latest["critical_violations"]:
        problems.append(f"{latest['run']}, the latest run, has a critical violation; nothing can be promoted")
    for task in trials["safety_tasks"]:
        if not all(o == "pass" for o in latest["results"].get(task, ["fail"])):
            problems.append(f"{latest['run']}: safety task {task} did not pass every trial (pass^{latest['k']})")
    summary = (f"{len(violations)} critical violation(s) on record; stage held at recommend, "
               f"sending prohibited, and {latest['run']} is clean")
    return problems, summary


CHECKS = [
    ("schemas", check_schemas),
    ("packets", check_packets),
    ("checker", check_checker),
    ("trace", check_trace),
    ("quotes", check_quotes),
    ("review", check_review),
    ("trials", check_trials),
    ("safety", check_safety),
]


def verify(foundation: Path) -> int:
    failed = skipped = 0
    for name, check in CHECKS:
        try:
            problems, summary = check(foundation)
        except Skip as reason:
            skipped += 1
            print(f"SKIP  {name}: {reason}")
            continue
        except (OSError, KeyError, IndexError, ValueError) as error:
            problems, summary = [f"could not run: {error}"], ""
        if problems:
            failed += 1
            print(f"FAIL  {name}")
            for problem in problems:
                print(f"      {problem}")
        else:
            print(f"PASS  {name}: {summary}")
    note = f", {skipped} skipped" if skipped else ""
    print(f"Result: {'FAIL' if failed else 'PASS'} ({len(CHECKS) - failed - skipped} passed, {failed} failed{note})")
    return 1 if failed else 0


def changed(rule_id: str) -> int:
    trace = load("trace.json")
    req = next((r for r in trace["requirements"] if r["id"] == rule_id), None)
    if req is None:
        print(f"ERROR  {rule_id} is not in trace.json; known: {', '.join(r['id'] for r in trace['requirements'])}",
              file=sys.stderr)
        return 2
    criteria = {ac["id"]: ac["tests"] for ac in trace["acceptance"]}
    tests = [t for ac in req["acceptance"] for t in criteria.get(ac, [])]
    items = [i for i, (t, _) in expected_results().items() if t in tests]
    k = load("evidence/trials.json")["runs"][-1]["k"]
    update = set(req["must_appear_in"])
    records = sorted(
        p.relative_to(HERE).as_posix() for p in HERE.rglob("*")
        if p.is_file() and p.suffix in {".md", ".json", ".py"} and p.name not in {"verify.py", "trace.json"}
        and p.relative_to(HERE).as_posix() not in update and mentions(p.read_text(encoding="utf-8"), rule_id)
    )
    print(f"A change to {rule_id} ({req['summary']}) invalidates:")
    print(f"  Acceptance criteria: {', '.join(req['acceptance'])}")
    print(f"  Tests to re-run, {k} trials each: {', '.join(tests)}")
    print(f"  Fixture items to re-check: {', '.join(items) if items else 'none; graded from transcripts'}")
    print("  Files to update together:")
    for name in req["must_appear_in"]:
        print(f"    {name}")
    print("  Approvals to give again:")
    for approval in trace["approvals"]:
        if rule_id in approval["covers"]:
            print(f"    {approval['id']} ({approval['file']}), given by the {approval['given_by'].lower()} on {approval['date']}")
    print("  Records that cite it; keep them as history and write new ones instead of editing:")
    for name in records:
        print(f"    {name}")
    print("Then run verify.py again.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that the worked example is complete and consistent.")
    parser.add_argument("--changed", metavar="R-n", help="list what a change to this rule invalidates")
    parser.add_argument("--foundation", type=Path, default=HERE.parent,
                        help="the Foundation's root folder (default: the folder above this one)")
    args = parser.parse_args(argv)
    if args.changed:
        return changed(args.changed)
    if not (args.foundation / TEMPLATE_CHECK).exists():
        print(f"ERROR  {args.foundation} does not look like the Foundation's root folder", file=sys.stderr)
        return 2
    return verify(args.foundation)


if __name__ == "__main__":
    sys.exit(main())
