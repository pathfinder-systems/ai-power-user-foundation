#!/usr/bin/env python3
"""Build the Foundation's release files from the repository.

    python scripts/build_release.py editions          rewrite the four complete editions
    python scripts/build_release.py editions --check  exit 1 if any edition is out of date
    python scripts/build_release.py zips              build the release from the committed HEAD
    python scripts/build_release.py verify            rebuild a release and compare it byte for byte

Editions are generated from the toolkit files in the working tree, following
the manifest below, and committed with them. Never edit an edition by hand.

`zips` reads only committed files (HEAD), so uncommitted edits never reach a
release. It refuses to build when the committed editions are out of date. It
writes the four toolkit ZIPs, SHA256SUMS.txt, and RELEASE_MANIFEST.json to
releases/<version>/, where <version> is the first version heading in
CHANGELOG.md.

Each ZIP holds its toolkit's numbered folder, exactly as in a clone, so
unzipping all four side by side gives the same layout and the cross-toolkit
commands work. Files are stored uncompressed, every timestamp is the commit
time, and the file attributes are fixed, so the bytes do not depend on the
Python version, its zlib library, or the operating system: any rebuild from
the same commit is byte-identical.

`verify` rebuilds the commit named in a release's RELEASE_MANIFEST.json into a
temporary folder and compares every file. It uses this script's build rules,
so run it with the script from the release's commit.

Standard library and git only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent

TOOLKITS = [
    {
        "folder": "01-agent-readiness-knowledge-elicitation-toolkit",
        "edition": "AGENT_READINESS_TOOLKIT_COMPLETE.md",
        "title": "Agent Readiness and Knowledge Elicitation Toolkit",
        "summary": "Platform-neutral guide, interview system, prompts, templates, examples, schema, and checklist for turning tacit knowledge into reliable agent workflows.",
        "separate": "The schema's valid and invalid examples (`schemas/examples/`) are separate files.",
        "sections": [
            ("Overview", "README.md"),
            ("Guide", "GUIDE.md"),
            ("Agent Readiness Interview", "AGENT_READINESS_INTERVIEW.md"),
            ("Workflow Extraction Prompt", "WORKFLOW_EXTRACTION_PROMPT.md"),
            ("Reusable Skill", "skills/agent-readiness-interviewer/SKILL.md"),
            ("Decision Framework Template", "templates/DECISION_FRAMEWORK_TEMPLATE.md"),
            ("Delegation Specification Template", "templates/DELEGATION_SPEC_TEMPLATE.md"),
            ("Agent Role Template", "templates/AGENT_ROLE_TEMPLATE.md"),
            ("Handoff Contract Template", "templates/HANDOFF_CONTRACT_TEMPLATE.md"),
            ("Completion Criteria Template", "templates/COMPLETION_CRITERIA_TEMPLATE.md"),
            ("Automation Candidate Scorecard", "templates/AUTOMATION_CANDIDATE_SCORECARD.md"),
            ("Email Triage Example", "examples/EMAIL_TRIAGE_EXAMPLE.md"),
            ("Research Workflow Example", "examples/RESEARCH_WORKFLOW_EXAMPLE.md"),
            ("Project Coordination Example", "examples/PROJECT_MANAGER_EXAMPLE.md"),
            ("Checklist", "CHECKLIST.md"),
        ],
        "schemas": [("Delegation Specification Schema", "schemas/DELEGATION_SPEC_SCHEMA.json")],
    },
    {
        "folder": "02-reliable-ai-workspace-toolkit",
        "edition": "RELIABLE_AI_WORKSPACE_TOOLKIT.md",
        "title": "Reliable AI Workspace Toolkit",
        "summary": "Platform-neutral guide, audit prompt, reusable skill, templates, examples, schema, and maintenance checklist.",
        "separate": "The instruction-file linter (`tools/instruction_lint.py`), the optional audit configuration example (`templates/AUDIT_CONFIG_EXAMPLE.yaml`), and the schema's examples (`schemas/examples/`) are separate files.",
        "sections": [
            ("Overview", "README.md"),
            ("Guide", "GUIDE.md"),
            ("Session Memory Protocol", "SESSION_MEMORY_PROTOCOL.md"),
            ("Document Classes and Archive Rules", "DOC_CLASSES_AND_ARCHIVE_RULES.md"),
            ("Instruction Files", "INSTRUCTION_FILES.md"),
            ("Paste-Ready Audit Prompt", "AI_WORKSPACE_AUDIT_PROMPT.md"),
            ("Reusable Skill", "skills/workspace-integrity-audit/SKILL.md"),
            ("Reusable Skill: Audit Procedure", "skills/workspace-integrity-audit/references/PROCEDURE.md"),
            ("Audit Report Template", "templates/AUDIT_REPORT_TEMPLATE.md"),
            ("Context Registry Template", "templates/CONTEXT_REGISTRY_TEMPLATE.md"),
            ("Source Authority Template", "templates/SOURCE_AUTHORITY_TEMPLATE.md"),
            ("Workstream Status Map Template", "templates/WORKSTREAM_STATUS_MAP_TEMPLATE.md"),
            ("Step Context Template", "templates/STEP_CONTEXT_TEMPLATE.md"),
            ("Sample Folder Structure", "examples/SAMPLE_FOLDER_STRUCTURE.md"),
            ("Sample Audit Report", "examples/SAMPLE_AUDIT_REPORT.md"),
            ("Checklist", "CHECKLIST.md"),
        ],
        "schemas": [("Audit Result Schema", "schemas/AUDIT_RESULT_SCHEMA.json")],
    },
    {
        "folder": "03-autonomous-agent-specification-evaluation-toolkit",
        "edition": "AUTONOMOUS_AGENT_SPECIFICATION_TOOLKIT_COMPLETE.md",
        "title": "Autonomous Agent Specification and Evaluation Toolkit",
        "summary": "Platform-neutral toolkit for reliable long-running agent work.",
        "separate": "The schema's valid and invalid examples (`schemas/examples/`) are separate files.",
        "sections": [
            ("Overview", "README.md"),
            ("Guide", "GUIDE.md"),
            ("Orchestration Guide", "ORCHESTRATION_GUIDE.md"),
            ("Long-Running Agent Harness", "LONG_RUNNING_AGENT_HARNESS.md"),
            ("Agent Behavior Tests", "AGENT_BEHAVIOR_TESTS.md"),
            ("Related Tools and Methods", "RELATED_TOOLS_AND_METHODS.md"),
            ("Specification Builder Prompt", "SPECIFICATION_BUILDER_PROMPT.md"),
            ("Specification Review Prompt", "SPECIFICATION_REVIEW_PROMPT.md"),
            ("Reusable Skill", "skills/specification-engineer/SKILL.md"),
            ("Self-Contained Problem Template", "templates/SELF_CONTAINED_PROBLEM_TEMPLATE.md"),
            ("Execution Specification Template", "templates/EXECUTION_SPEC_TEMPLATE.md"),
            ("Constraint Architecture Template", "templates/CONSTRAINT_ARCHITECTURE_TEMPLATE.md"),
            ("Task Decomposition Template", "templates/TASK_DECOMPOSITION_TEMPLATE.md"),
            ("Acceptance Criteria Template", "templates/ACCEPTANCE_CRITERIA_TEMPLATE.md"),
            ("Evaluation Plan Template", "templates/EVALUATION_PLAN_TEMPLATE.md"),
            ("Test Case Template", "templates/TEST_CASE_TEMPLATE.md"),
            ("Progress Log Template", "templates/PROGRESS_LOG_TEMPLATE.md"),
            ("Planner–Worker Contract", "templates/PLANNER_WORKER_CONTRACT.md"),
            ("Session Handoff Template", "templates/SESSION_HANDOFF_TEMPLATE.md"),
            ("Task Order Template", "templates/TASK_ORDER_TEMPLATE.md"),
            ("Research Example", "examples/RESEARCH_PROJECT_SPEC.md"),
            ("Content Example", "examples/CONTENT_PROJECT_SPEC.md"),
            ("Software Example", "examples/SOFTWARE_FEATURE_SPEC.md"),
            ("Checklist", "CHECKLIST.md"),
        ],
        "schemas": [("Execution Specification Schema", "schemas/EXECUTION_SPEC_SCHEMA.json")],
    },
    {
        "folder": "04-ai-assisted-systems-engineering-handbook",
        "edition": "AI_ASSISTED_SYSTEMS_ENGINEERING_HANDBOOK_COMPLETE.md",
        "title": "AI-Assisted Systems Engineering Handbook",
        "summary": "Platform-neutral handbook, harness, templates, checklists, examples, and schema for trustworthy AI-assisted development.",
        "separate": "The packet checker (`tools/template_check.py`) and the schema's examples (`schemas/examples/`) are separate files.",
        "sections": [
            ("Overview", "README.md"),
            ("Handbook", "HANDBOOK.md"),
            ("Engineering Harness", "ENGINEERING_HARNESS.md"),
            ("Operating Conventions", "OPERATING_CONVENTIONS.md"),
            ("Code Graph Workflow", "CODE_GRAPH_WORKFLOW.md"),
            ("Scheduled Agent Operator Pattern", "SCHEDULED_AGENT_OPERATOR_PATTERN.md"),
            ("Hooks as Enforcement", "HOOKS_AS_ENFORCEMENT.md"),
            ("Agent Threat Model", "AGENT_THREAT_MODEL.md"),
            ("Verification-First Engineering", "VERIFICATION_FIRST_ENGINEERING.md"),
            ("Quick Start", "QUICK_START.md"),
            ("Reusable Skill", "skills/verified-change/SKILL.md"),
            ("Task Contract", "templates/TASK_CONTRACT.md"),
            ("Completion Packet", "templates/COMPLETION_PACKET.md"),
            ("Blocker Packet", "templates/BLOCKER_PACKET.md"),
            ("Review Packet", "templates/REVIEW_PACKET.md"),
            ("Promotion Review", "templates/PROMOTION_REVIEW.md"),
            ("Architecture Decision Record", "templates/ARCHITECTURE_DECISION_RECORD.md"),
            ("AGENTS.md Template", "templates/AGENTS_MD_TEMPLATE.md"),
            ("Shadow Comparison Plan", "templates/SHADOW_COMPARISON_PLAN.md"),
            ("Pre-Implementation Checklist", "checklists/PRE_IMPLEMENTATION.md"),
            ("Architecture Review Checklist", "checklists/ARCHITECTURE_REVIEW.md"),
            ("Contract Change Checklist", "checklists/CONTRACT_CHANGE.md"),
            ("AI-Generated Change Review Checklist", "checklists/AI_GENERATED_CHANGE_REVIEW.md"),
            ("Test Integrity Checklist", "checklists/TEST_INTEGRITY.md"),
            ("Security Review Checklist", "checklists/SECURITY_REVIEW.md"),
            ("Promotion Gates Checklist", "checklists/PROMOTION_GATES.md"),
            ("Git Session Checklist", "checklists/GIT_SESSION.md"),
            ("Example: Focused Bug Fix", "examples/FOCUSED_BUG_FIX.md"),
            ("Example: API Contract Change", "examples/API_CONTRACT_CHANGE.md"),
            ("Example: Data Pipeline Change", "examples/DATA_PIPELINE_CHANGE.md"),
            ("Example: Background Job Change", "examples/BACKGROUND_JOB_CHANGE.md"),
        ],
        "schemas": [("Task Contract Schema", "schemas/TASK_CONTRACT_SCHEMA.json")],
    },
]

# Files that ship in a toolkit folder but are not part of its reading edition.
NOT_IN_EDITION = {"LICENSE.md", "DISCORD_POST.md"}

Reader = Callable[[str], str]


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def working_tree(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def at(ref: str) -> Reader:
    """A reader for the files committed at ref."""

    def read(path: str) -> str:
        return git("show", f"{ref}:{path}").decode("utf-8")

    return read


class ReleaseError(Exception):
    pass


def read_blobs(commit: str, paths: list[str]) -> dict[str, bytes]:
    """Read many committed files with one git process."""
    request = "".join(f"{commit}:{path}\n" for path in paths).encode("utf-8")
    out = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "--batch"], input=request, capture_output=True, check=True
    ).stdout
    blobs: dict[str, bytes] = {}
    pos = 0
    for path in paths:
        end = out.index(b"\n", pos)
        header = out[pos:end].split()
        if header[-1] == b"missing":
            raise ReleaseError(f"{path} is not in commit {commit[:7]}")
        start = end + 1
        blobs[path] = out[start:start + int(header[2])]
        pos = start + int(header[2]) + 1
    return blobs


def version(read: Reader) -> str:
    match = re.search(r"^## (\d+\.\d+(?:\.\d+)?)\b", read("CHANGELOG.md"), re.MULTILINE)
    if not match:
        raise SystemExit("CHANGELOG.md has no version heading such as '## 1.1'.")
    return match.group(1)


def section_body(text: str, keep_title: bool) -> str:
    """The file's text without its own H1 title (skills keep their frontmatter)."""
    if not keep_title:
        lines = text.split("\n")
        if lines and lines[0].startswith("# "):
            lines = lines[1:]
        text = "\n".join(lines)
    return text.strip("\n") + "\n"


def build_edition(toolkit: dict, read: Reader) -> str:
    folder = toolkit["folder"]
    parts = [
        f"# {toolkit['title']} — Complete Edition\n",
        f"\n> {toolkit['summary']}\n",
        # The notice comes before anything the reader is told to do, as it does in each toolkit's README.
        "\n> Before you rely on any of it, read [Use at your own risk](#use-at-your-own-risk).\n",
        f"\n> Single-file reading edition of version {version(read)}, generated from the toolkit's files. "
        f"It holds every guide, prompt, template, checklist, example, and schema. {toolkit['separate']} "
        "Get them from the repository or the toolkit ZIP. The license is at the end.\n",
    ]
    for title, source in toolkit["sections"]:
        keep = source.endswith("SKILL.md")
        body = section_body(read(f"{folder}/{source}"), keep)
        # The license file is not beside a single-file edition; its text is at the end.
        body = body.replace("[LICENSE.md](LICENSE.md)", "[License](#license), at the end of this file")
        parts.append(f"\n---\n\n# {title}\n\n" + body)
    for title, source in toolkit["schemas"]:
        schema = read(f"{folder}/{source}").strip("\n")
        parts.append(
            f"\n---\n\n# {title}\n\nFile: `{source}`. Valid and invalid examples are in `schemas/examples/`.\n\n"
            f"```json\n{schema}\n```\n"
        )
    parts.append(f"\n---\n\n# License\n\n```text\n{read('LICENSE').strip(chr(10))}\n```\n")
    return "".join(parts)


def edition_coverage(toolkit: dict, files: list[str]) -> list[str]:
    """Markdown and JSON files in the folder that the manifest leaves out."""
    folder = toolkit["folder"]
    listed = {source for _, source in toolkit["sections"]} | {source for _, source in toolkit["schemas"]}
    problems = []
    for path in files:
        rel = path[len(folder) + 1:]
        name = rel.rsplit("/", 1)[-1]
        if rel == toolkit["edition"] or name in NOT_IN_EDITION or rel.startswith("schemas/examples/"):
            continue
        if rel.endswith((".md", ".json")) and rel not in listed:
            problems.append(f"{folder}/{rel} is not in the edition manifest")
    return problems


def cmd_editions(check: bool) -> int:
    stale = []
    for toolkit in TOOLKITS:
        folder = toolkit["folder"]
        files = sorted(
            p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*") if p.is_file()
        )
        problems = edition_coverage(toolkit, files)
        if problems:
            print("\n".join(problems))
            return 1
        text = build_edition(toolkit, working_tree)
        target = ROOT / folder / toolkit["edition"]
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if text != current:
            stale.append(target.relative_to(ROOT).as_posix())
            if not check:
                target.write_bytes(text.encode("utf-8"))
    if check:
        if stale:
            print("Out of date (run: python scripts/build_release.py editions):")
            print("\n".join(f"  {path}" for path in stale))
            return 1
        print("All four editions are up to date.")
        return 0
    print("Rewrote: " + (", ".join(stale) if stale else "nothing; all editions were current"))
    return 0


def build_zips(ref: str, target: Path | None, quiet: bool = False) -> Path:
    """Write the release files for the commit at ref; return the folder written."""
    commit = git("rev-parse", f"{ref}^{{commit}}").decode().strip()
    stamp = int(git("show", "-s", "--format=%ct", commit).decode().strip())
    when = datetime.fromtimestamp(stamp, tz=timezone.utc)
    folders = [toolkit["folder"] for toolkit in TOOLKITS]
    listing = sorted(git("ls-tree", "-r", "--name-only", commit, "--", *folders).decode().splitlines())
    blobs = read_blobs(commit, listing + ["CHANGELOG.md", "LICENSE"])

    def read(path: str) -> str:
        return blobs[path].decode("utf-8")

    release = version(read)
    for toolkit in TOOLKITS:
        path = f"{toolkit['folder']}/{toolkit['edition']}"
        if build_edition(toolkit, read) != read(path):
            raise ReleaseError(f"The committed {path} is out of date. Regenerate the editions and commit them first.")
    target = target or ROOT / "releases" / release
    target.mkdir(parents=True, exist_ok=True)
    manifest = {"version": release, "commit": commit, "commit_time": when.isoformat(), "packages": []}
    sums = []
    for toolkit in TOOLKITS:
        folder = toolkit["folder"]
        paths = [path for path in listing if path.startswith(folder + "/")]
        archive_path = target / f"{folder.split('-', 1)[1]}.zip"
        files = []
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_STORED) as archive:
            for path in paths:
                data = blobs[path]
                info = zipfile.ZipInfo(path, date_time=when.timetuple()[:6])
                info.compress_type = zipfile.ZIP_STORED
                info.create_system = 3  # Unix, so the attributes below read the same everywhere
                info.external_attr = 0o100644 << 16  # regular file, rw-r--r--
                archive.writestr(info, data)
                files.append({"path": info.filename, "sha256": hashlib.sha256(data).hexdigest()})
        digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        sums.append(f"{digest}  {archive_path.name}")
        manifest["packages"].append({"file": archive_path.name, "sha256": digest, "files": files})
        if not quiet:
            print(f"{archive_path.name}: {len(files)} files, sha256 {digest[:16]}...")
    (target / "SHA256SUMS.txt").write_bytes(("\n".join(sums) + "\n").encode("utf-8"))
    (target / "RELEASE_MANIFEST.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
    if not quiet:
        print(f"Version {release} from {commit[:7]} written to {target}")
    return target


def cmd_zips(out: Path | None) -> int:
    try:
        build_zips("HEAD", out)
    except ReleaseError as error:
        print(error)
        return 1
    return 0


def cmd_verify(folder: Path | None) -> int:
    folder = folder or ROOT / "releases" / version(at("HEAD"))
    manifest = folder / "RELEASE_MANIFEST.json"
    if not manifest.is_file():
        print(f"No RELEASE_MANIFEST.json in {folder}")
        return 2
    commit = json.loads(manifest.read_text(encoding="utf-8"))["commit"]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            rebuilt = build_zips(commit, Path(tmp), quiet=True)
        except (ReleaseError, subprocess.CalledProcessError) as error:
            print(f"Could not rebuild {commit[:7]}: {error}")
            return 2
        expected = {p.name: p.read_bytes() for p in rebuilt.iterdir()}
        found = {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}
    ok = True
    for name in sorted(expected.keys() | found.keys()):
        if name not in found:
            state, ok = "MISSING", False
        elif name not in expected:
            state, ok = "EXTRA  ", False
        elif found[name] == expected[name]:
            state = "MATCH  "
        else:
            state, ok = "DIFFERS", False
        print(f"{state}  {name}")
    print(f"Result: {'PASS' if ok else 'FAIL'}; {folder} against a rebuild of {commit[:7]}")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the Foundation's release files.")
    sub = parser.add_subparsers(dest="command", required=True)
    editions = sub.add_parser("editions", help="rewrite the complete editions from the toolkit files")
    editions.add_argument("--check", action="store_true", help="report out-of-date editions; change nothing")
    zips = sub.add_parser("zips", help="build the ZIPs, checksums, and manifest from HEAD")
    zips.add_argument("--out", type=Path, help="output folder (default: releases/<version>/)")
    check = sub.add_parser("verify", help="rebuild a release from its recorded commit and compare every file")
    check.add_argument("folder", nargs="?", type=Path, help="release folder (default: releases/<version>/)")
    args = parser.parse_args(argv)
    if args.command == "editions":
        return cmd_editions(args.check)
    if args.command == "verify":
        return cmd_verify(args.folder)
    return cmd_zips(args.out)


if __name__ == "__main__":
    # UTF-8 wherever the output goes, so a character in a file name or a quoted line cannot stop the report.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
