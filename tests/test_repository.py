"""Consistency checks across the repository: editions, licenses, routes, and examples.

Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLKITS = sorted(p for p in ROOT.iterdir() if p.is_dir() and re.match(r"\d\d-", p.name))
EDITIONS = {
    "AGENT_READINESS_TOOLKIT_COMPLETE.md",
    "RELIABLE_AI_WORKSPACE_TOOLKIT.md",
    "AUTONOMOUS_AGENT_SPECIFICATION_TOOLKIT_COMPLETE.md",
    "AI_ASSISTED_SYSTEMS_ENGINEERING_HANDBOOK_COMPLETE.md",
}
# First path segments that name real places inside a toolkit.
TOOLKIT_DIRS = ("templates/", "schemas/", "tools/", "checklists/", "examples/", "skills/")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODE_RE = re.compile(r"`([^`\n]+)`")


def tracked_markdown() -> list[Path]:
    names = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "*.md"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    files = [ROOT / name for name in names if (ROOT / name).exists()]
    files += [p for p in ROOT.rglob("*.md") if p.parent != ROOT / "audits" and "audits" not in p.parts]
    return sorted({p for p in files if p.name not in EDITIONS and "releases" not in p.parts})


def toolkit_of(path: Path) -> Path | None:
    for toolkit in TOOLKITS:
        if toolkit in path.parents:
            return toolkit
    return None


class RepositoryTests(unittest.TestCase):
    def test_editions_are_up_to_date(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_release.py"), "editions", "--check"],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_every_toolkit_license_matches_the_root_license(self) -> None:
        root = (ROOT / "LICENSE").read_bytes()
        for toolkit in TOOLKITS:
            with self.subTest(toolkit=toolkit.name):
                self.assertEqual((toolkit / "LICENSE.md").read_bytes(), root)

    def test_the_risk_notice_is_linked_before_the_first_section(self) -> None:
        """A reader who opens a toolkit README or edition on its own meets the notice before any instructions."""
        for toolkit in TOOLKITS:
            editions = [p for p in toolkit.glob("*.md") if p.name in EDITIONS]
            for path in [toolkit / "README.md", *editions]:
                with self.subTest(path=path.relative_to(ROOT).as_posix()):
                    text = path.read_text(encoding="utf-8")
                    # Every heading after the title, at any level, comes after the link.
                    second_heading = [m.start() for m in re.finditer(r"^#{1,6} ", text, re.MULTILINE)][1]
                    link = text.find("](#use-at-your-own-risk)")
                    self.assertNotEqual(link, -1)
                    self.assertLess(link, second_heading)
                    if path.name in EDITIONS:
                        # So does the edition's note on where to get the files it does not hold.
                        self.assertLess(link, text.index("Single-file reading edition"))
                        self.assertLess(link, text.index("Get them from"))
                    self.assertRegex(text, r"(?m)^## Use at your own risk$")

    def test_markdown_links_resolve(self) -> None:
        broken = []
        for path in tracked_markdown():
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
            for target in LINK_RE.findall(text):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                if not (path.parent / target.split("#")[0]).exists():
                    broken.append(f"{path.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_backtick_routes_resolve(self) -> None:
        """A path like `templates/X.md` or `schemas/X.json` in a toolkit must exist."""
        all_names = {p.name for p in ROOT.rglob("*") if p.is_file()}
        # Names of files in a user's project, or produced by the release build.
        not_ours = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "AGENT.md", "CONTRIBUTING.md", "RELEASE_MANIFEST.json"}
        broken = []
        for path in tracked_markdown():
            toolkit = toolkit_of(path)
            in_example = "examples" in path.relative_to(ROOT).parts
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
            for match in CODE_RE.finditer(text):
                span = match.group(1).strip()
                if " " in span or "<" in span or "*" in span:
                    continue
                if span.startswith("../"):
                    if not (path.parent / span).exists():
                        broken.append(f"{path.relative_to(ROOT)} -> {span}")
                    continue
                if span.startswith(TOOLKIT_DIRS) and toolkit is not None:
                    # "Toolkit 04's `templates/X.md`" points into another toolkit.
                    named = re.search(r"Toolkit (\d\d)\D{0,12}$", text[max(0, match.start() - 40):match.start()])
                    home = next((t for t in TOOLKITS if named and t.name.startswith(named.group(1))), toolkit)
                    if not (home / span.rstrip("/")).exists():
                        broken.append(f"{path.relative_to(ROOT)} -> {span}")
                    continue
                if in_example or span in not_ours:
                    continue
                if re.fullmatch(r"[A-Z][A-Z0-9_]+\.(md|json|py)", span) and span not in all_names:
                    broken.append(f"{path.relative_to(ROOT)} -> {span}")
        self.assertEqual(broken, [])

    def test_scorecard_bands_cover_every_possible_score(self) -> None:
        text = (ROOT / "01-agent-readiness-knowledge-elicitation-toolkit" / "templates"
                / "AUTOMATION_CANDIDATE_SCORECARD.md").read_text(encoding="utf-8")
        deductions = [int(n) for n in re.findall(r"^\| [^|]+ \| -(\d+) \|$", text, re.MULTILINE)]
        factors = len(re.findall(r"^\| [A-Z][a-z]+(?: [a-z]+)? \| [^|]+ \| [^|]+ \| +\| +\|$", text, re.MULTILINE))
        self.assertEqual(factors, 12)
        self.assertEqual(len(deductions), 8)
        self.assertEqual(sum(deductions), 30)
        low, high = -sum(deductions), factors * 3
        bands = []
        for line in re.findall(r"^\| (.+?) \| [A-Z][^|]+ \|$", text.split("## Interpretation")[1], re.MULTILINE):
            match = re.fullmatch(r"(-?\d+) to (-?\d+)", line.strip())
            if match:
                bands.append((int(match.group(1)), int(match.group(2))))
            elif line.strip().startswith("below "):
                bands.append((low, int(re.search(r"\d+", line).group()) - 1))
        self.assertEqual(len(bands), 4)
        for score in range(low, high + 1):
            with self.subTest(score=score):
                self.assertEqual(sum(1 for a, b in bands if a <= score <= b), 1)

    def test_sample_audit_ids_match_between_report_and_json(self) -> None:
        folder = ROOT / "02-reliable-ai-workspace-toolkit"
        report = (folder / "examples" / "SAMPLE_AUDIT_REPORT.md").read_text(encoding="utf-8")
        data = json.loads((folder / "schemas" / "examples" / "sample_audit.valid.json").read_text(encoding="utf-8"))
        summary_ids = set(re.findall(r"^\| (F-\d{3}) \|", report, re.MULTILINE))
        detail_ids = set(re.findall(r"^## (F-\d{3}) ", report, re.MULTILINE))
        change_ids = set(re.findall(r"^\| (C-\d{3}) \|", report, re.MULTILINE))
        self.assertEqual(summary_ids, {"F-001", "F-002", "F-003", "F-004"})
        self.assertEqual(change_ids, {"C-001", "C-002", "C-003", "C-004"})
        self.assertEqual(summary_ids, detail_ids)
        self.assertEqual(summary_ids, {f["id"] for f in data["findings"]})
        self.assertEqual(change_ids, {c["id"] for c in data["proposed_changes"]})

    def test_each_toolkit_has_a_skill_that_loads_in_layers(self) -> None:
        """A skill names its folder, keeps a short description, names every file it carries, and says what to do alone."""
        for toolkit in TOOLKITS:
            skills = sorted(toolkit.glob("skills/*/SKILL.md"))
            with self.subTest(toolkit=toolkit.name):
                self.assertEqual(len(skills), 1)
            for skill in skills:
                with self.subTest(skill=skill.relative_to(ROOT).as_posix()):
                    text = skill.read_text(encoding="utf-8")
                    front = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
                    self.assertIsNotNone(front)
                    self.assertEqual(re.search(r"(?m)^name: (\S+)$", front.group(1)).group(1), skill.parent.name)
                    self.assertLessEqual(len(re.search(r"(?m)^description: (.+)$", front.group(1)).group(1)), 1024)
                    self.assertIn("## What to load, and when", text)
                    self.assertIn("copied out without its", text)
                    carried = sorted(p.relative_to(skill.parent).as_posix() for p in skill.parent.rglob("*")
                                     if p.is_file() and p != skill)
                    for name in carried:
                        self.assertIn(f"`{name}`", text)
                    for name in re.findall(r"`(references/[^`\s]+)`", text):
                        self.assertIn(name, carried)

    def test_a_skill_copied_out_alone_still_says_what_to_deliver(self) -> None:
        """With only SKILL.md, the fallback names no file, says what to do, and the file spells out what to deliver.

        For each skill: the words its fallback must hold, the section of SKILL.md they send the reader to, and
        each template the copy has none of, with the words after which SKILL.md lists its sections, in order.
        """
        handbook = "04-ai-assisted-systems-engineering-handbook/templates/"
        standalone = {
            "agent-readiness-interviewer": ("produce the required outputs under their names", "## Required outputs", []),
            "workspace-integrity-audit": ("write the report with these sections, in order", "## Procedure",
                                          [("02-reliable-ai-workspace-toolkit/templates/AUDIT_REPORT_TEMPLATE.md",
                                            "write the report with these sections, in order:")]),
            "specification-engineer": ("follow the steps below", "## Procedure", []),
            "verified-change": ("return a packet with the sections named in step 8, or a blocker packet with the "
                                "sections named under the stop conditions", "## Procedure",
                                [(handbook + "COMPLETION_PACKET.md", "Return the completion packet, with these sections:"),
                                 (handbook + "BLOCKER_PACKET.md", "The blocker packet has these sections:")]),
        }
        # The only sections listed with more than their name: a note that says what the section holds.
        notes = ("scope and limitations (included, excluded, inaccessible or unverified, tools used)",
                 "detailed findings, each with its id, category, severity, confidence, evidence, and proposed fix")
        skills = {path.parent.name: path for toolkit in TOOLKITS for path in toolkit.glob("skills/*/SKILL.md")}
        self.assertEqual(set(skills), set(standalone))
        for name, (words, heading, templates) in standalone.items():
            with self.subTest(skill=name):
                text = skills[name].read_text(encoding="utf-8")
                fallback = next(p for p in text.split("\n\n") if "copied out without its" in p)
                self.assertIn(words, fallback)
                # A file the copy does not have, named in code marks or not: a path, or a name with an extension.
                self.assertNotRegex(fallback.split("copied out without its", 1)[1],
                                    r"`[^`]*[/.][^`]*`|\w/\w|\b[\w-]+\.[A-Za-z]{2,4}\b", "a file the copy does not have")
                body = text.split(f"\n{heading}\n", 1)
                self.assertEqual(len(body), 2, heading)
                self.assertRegex(body[1].split("\n## ", 1)[0], r"(?m)^(?:- |\d+\. )\S", heading)
                for template, listed_after in templates:
                    sections = re.findall(r"(?m)^## (?:\d+\. )?(.+?)\s*$", (ROOT / template).read_text(encoding="utf-8"))
                    self.assertTrue(sections, template)
                    self.assertEqual(text.count(listed_after), 1, listed_after)
                    listed = text.split(listed_after, 1)[1].split("\n", 1)[0].split(". ", 1)[0].rstrip(".")
                    items = [item.strip().lower() for item in listed.split(";")]
                    self.assertEqual(len(items), len(sections), f"{template}: {items}")
                    # Each section by its name alone, or with one of the notes the skills give, word for word.
                    for item, section in zip(items, sections):
                        self.assertIn(item, (section.lower(), *(note for note in notes if note.startswith(section.lower()))),
                                      f"{template}: {section!r} is listed as {item!r}")


if __name__ == "__main__":
    unittest.main()
