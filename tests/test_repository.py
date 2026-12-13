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
# The one way this repository's Markdown writes a link: [text](path) on one line, with no [ that a backslash precedes,
# no bracket in its text, and no space, parenthesis, angle bracket, or title in its path (see markdown_links).
LINK = re.compile(r"(?<!\\)\[[^\[\]\n]*\]\(([^\s()<>]+)\)")
# A line that opens or closes a fenced block: ``` or ~~~, and what follows it.
FENCE_LINE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
# A table's separator row, such as |---|:-:|, or ---|--- with no outer pipes.
TABLE_SEPARATOR = re.compile(r"\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)+\|?[ \t]*|\|[ \t]*:?-+:?[ \t]*\|?[ \t]*")
# A web address GitHub shows as a link, up to the next space or <, whatever it holds. GitHub links one in any
# case, ftp:// too, and after an underscore or a digit, so any of these starts one here.
WEB_ADDRESS = re.compile(r"(?i)(?:https?://|ftp://|www\.)[^\s<]*")
CODE_RE = re.compile(r"`([^`\n]+)`")


# The only sections a skill lists with more than their name: a note that says what the section holds.
SECTION_NOTES = ("scope and limitations (included, excluded, inaccessible or unverified, tools used)",
                 "detailed findings, each with its id, category, severity, confidence, evidence, and proposed fix")
# A file a skill's copy does not have, named in code marks or not: a path, with / or \ and from . or .. too, a name
# with an extension, or a name in capitals, such as README.
FILE_NAMED = re.compile(r"`[^`]*[/\\.][^`]*`|\w[/\\]\w|(?<![\w.])\.{1,2}[/\\]|\b[\w-]+\.[A-Za-z][A-Za-z0-9]{1,9}\b"
                        r"|\b[A-Z][A-Z0-9_]{3,}\b")
# Each skill's paragraph for a copy made without its folder, as reviewed, word for word: a file it names before or
# after the words "copied out without its" is one the copy may not have, so any change to it is reviewed again.
STANDALONE = {
    "agent-readiness-interviewer":
        "These files are in the Agent Readiness and Knowledge Elicitation Toolkit, one folder up from `skills/`. If this "
        "skill was copied out without its toolkit, they are not there: run the phases below from this file, produce the "
        "required outputs under their names, say which templates were unavailable, and do not invent their fields.",
    "workspace-integrity-audit":
        "The `references/` folder travels with this skill. The tool, template, and schema are in the toolkit, one folder "
        "up from `skills/`. If this skill was copied out without its toolkit, they are not there: follow the steps "
        "below, and write the report with these sections, in order: report metadata; executive summary; scope and "
        "limitations (included, excluded, inaccessible or unverified, tools used); workspace map; health scorecard; "
        "findings summary; detailed findings, each with its ID, category, severity, confidence, evidence, and proposed "
        "fix; likely wrong-answer or wrong-action scenarios; retrieval test results; prioritized remediation plan; "
        "proposed change set; suggested recurring checks; machine-readable result; final statement. Do the linter's "
        "checks by reading, say so under tools used, and do not write a substitute for a missing file.",
    "specification-engineer":
        "These files are in the Autonomous Agent Specification and Evaluation Toolkit, one folder up from `skills/`. If "
        "this skill was copied out without its toolkit, they are not there: follow the steps below from this file, say "
        "which templates were unavailable, and do not invent their fields.",
    "verified-change":
        "These files are in the AI-Assisted Systems Engineering Handbook, one folder up from `skills/`. If this skill "
        "was copied out without its handbook, they are not there: follow the steps below from this file, return a "
        "packet with the sections named in step 8, or a blocker packet with the sections named under the stop "
        "conditions, say which files were unavailable, and do not invent their fields.",
}


# Words that speak of the skill without its folder: a copy of it, alone, separately, or without its toolkit or
# handbook. A list of words cannot hold every way to say it, so a paragraph worded otherwise is not caught here; each
# change to a skill is read by a person as well.
COPY_ALONE = re.compile(r"\b(?:alone|standalone|on (?:its|their) own|by (?:itself|themselves)"
                        r"|separately|in isolation|apart from (?:its|this|the) (?:toolkit|handbook|folder|files)"
                        r"|(?:without|outside) (?:its|this|the) (?:toolkit|handbook|folder|files|other files)"
                        r"|cop(?:y|ies|ied|ying)(?: of)? (?:this|the) skill"
                        r"|(?:this|the) skill (?:is|was|gets|got|has been) (?:copied|moved|taken)"
                        r"|cop(?:y|ies|ied|ying) (?:it |this )?out)\b", re.IGNORECASE)


def shown_line(words: str) -> tuple[str, list[str]]:
    """(a line or table cell as GitHub reads it for links, what in it is refused).

    Read left to right, as Markdown reads it: a backslash escapes the
    character after it; a run of backticks opens code that the next run
    exactly as long closes, and code is kept as spaces, so a link inside it is
    not followed; a comment, <!-- to -->, is kept as spaces too. A run that
    no run closes on the line is refused, since GitHub may read code running
    on into the next line; so are a comment that does not close on its line,
    HTML or a link in <>, which this check does not read, a web address that
    holds a [ or `, which GitHub shows as part of the address, and a $ that
    could start math, which GitHub reads otherwise: one not followed by a
    digit, since math does not end at a $ before a digit.
    """
    kept, problems, at = [], [], 0
    while at < len(words):
        address = WEB_ADDRESS.match(words, at)
        if words[at] == "\\":
            kept.append(words[at:at + 2])
            at += 2
        elif words[at] == "`":
            ticks = re.match(r"`+", words[at:]).group(0)
            close = re.compile(rf"(?<!`){ticks}(?!`)").search(words, at + len(ticks))
            if close:
                kept.append(" " * (close.end() - at))
                at = close.end()
            else:
                problems.append("a ` that no ` as long closes on its line, so GitHub may read code running on into "
                                "the next line; close the code on its line, or escape the ` as \\`")
                kept.append(ticks)
                at += len(ticks)
        elif words.startswith("<!--", at):
            end = words.find("-->", at + 4)
            if end == -1:
                problems.append("a comment that does not close on its line; close it with --> on the same line")
                break
            kept.append(" " * (end + 3 - at))
            at = end + 3
        elif re.match(r"<[A-Za-z/?!]", words[at:]):
            problems.append("HTML or a link in <>, which this check does not read; write [text](path), or put it in "
                            "`code`")
            kept.append(words[at])
            at += 1
        elif address:
            if re.search(r"[\[`]", address.group(0)):
                problems.append("a web address that holds a [ or `, which GitHub shows as part of the address; end "
                                "the address with a space before it")
            kept.append(address.group(0))
            at = address.end()
        elif words[at] == "$" and not words[at + 1:at + 2].isdigit():
            problems.append("a $ that may start math, which GitHub reads otherwise than as written; put it in `code`, "
                            "or escape it as \\$")
            kept.append(words[at])
            at += 1
        else:
            kept.append(words[at])
            at += 1
    return "".join(kept), problems


def markdown_links(text: str) -> tuple[list[str], list[str]]:
    """(the path of each link in Markdown, what in it is refused, each with its line number).

    The repository writes a link one way, [text](path) on one line (see LINK),
    so each line can be read alone: a link is followed unless it is in a
    fenced block, ``` or ~~~ closed by a fence of the same kind at least as
    long, or in code or a comment on its line (see shown_line). A table row is
    read cell by cell, as GitHub splits it before it reads links or code, and
    each line of a table starts with |, so a row is known by its first
    character. Whatever could make a link, or hide one, another way is
    refused by name rather than guessed at: a ]( that does not end the text
    of such a link, so a link written over two lines, with a title, a space,
    a parenthesis, or an angle bracket in its path, a bracket in its text, or
    a backslash before its [; a link reference definition or footnote, ]:;
    and a table line that does not start with |. A refusal can be wrong only
    by reading too much, such as a ]( inside an indented code block.
    """
    links, problems = [], []
    fence, table, previous = None, False, ""
    for number, line in enumerate(text.split("\n"), 1):
        opener = FENCE_LINE.fullmatch(line)
        if fence:
            if opener and opener.group(1)[0] == fence[0] and len(opener.group(1)) >= len(fence) \
                    and not opener.group(2).strip():
                fence = None
            continue
        if opener and not (opener.group(1)[0] == "`" and "`" in opener.group(2)):
            fence, table, previous = opener.group(1), False, ""
            continue
        inner = re.sub(r"^(?:[ \t]*>)*[ \t]*", "", line)
        if not inner:
            table = False
        elif TABLE_SEPARATOR.fullmatch(inner):
            if not (inner.startswith("|") and previous.startswith("|")):
                problems.append(f"{number}: a table whose header or separator row does not start with |; start each "
                                f"line of the table with |")
            table = True
        elif table and not inner.startswith("|"):
            problems.append(f"{number}: a line GitHub reads as a row of the table above; start it with |, or put a "
                            f"blank line before it")
        previous = inner
        for cell in re.split(r"(?<!\\)\|", inner) if inner.startswith("|") else [line]:
            shown, refused = shown_line(cell)
            problems += [f"{number}: {what}" for what in refused]
            ends = set()
            for link in LINK.finditer(shown):
                links.append(link.group(1))
                ends.add(link.start(1) - 2)
            # A ] that a backslash escapes ends no link text, so it is not read.
            for other in re.finditer(r"(?<!\\)(?:\\\\)*\]\(", shown):
                if other.end() - 2 not in ends:
                    problems.append(f"{number}: a link not written [text](path) on one line, with no bracket in its "
                                    f"text, no backslash before its [, and no title, space, parenthesis, or angle "
                                    f"bracket in its path; write it so")
            if re.search(r"(?<!\\)(?:\\\\)*\]:", shown):
                problems.append(f"{number}: a link reference definition or footnote, ]:, which this check does not "
                                f"read; write the link as [text](path), or escape the bracket as \\]")
    return links, problems


def standalone_problems(text: str, name: str) -> list[str]:
    """What is wrong with what a skill's SKILL.md says about a copy made without its folder.

    One paragraph may speak of it, and it must be the reviewed one, word for word, so neither a change to it nor a
    second paragraph, such as one that sends the reader to a file the copy does not have, passes unreviewed.
    """
    said = [paragraph for paragraph in text.split("\n\n") if COPY_ALONE.search(paragraph)]
    if len(said) != 1:
        return [f"{len(said)} paragraphs speak of a copy made without the folder; keep only the reviewed one"]
    if said[0] != STANDALONE[name]:
        return ["the paragraph on a copy made without the folder is not the reviewed one, word for word"]
    return []


def fallback_problems(fallback: str, words: str) -> list[str]:
    """What is wrong with what a skill says to do when copied out without its folder: the words it must hold, no file."""
    problems = [] if words in fallback else [f"does not say {words!r}"]
    named = FILE_NAMED.search(fallback.split("copied out without its", 1)[-1])
    return problems + ([f"names {named.group(0)!r}, which the copy does not have"] if named else [])


def section_list_problems(listed: str, sections: list[str]) -> list[str]:
    """What is wrong with a skill's list of a template's sections, given as "a; b; c".

    Each section in order, by its name alone, or with one of SECTION_NOTES, word for word, so no wording such as
    "if useful" or "(optional)" lets a copy leave a section out.
    """
    items = [item.strip().lower() for item in listed.split(";")]
    if len(items) != len(sections):
        return [f"lists {len(items)} sections, not {len(sections)}: {items}"]
    return [f"{section!r} is listed as {item!r}" for item, section in zip(items, sections)
            if item not in (section.lower(), *(note for note in SECTION_NOTES if note.startswith(section.lower())))]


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
        broken, refused = [], []
        for path in tracked_markdown():
            links, problems = markdown_links(path.read_text(encoding="utf-8"))
            refused += [f"{path.relative_to(ROOT)}:{problem}" for problem in problems]
            for target in links:
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                if not (path.parent / target.split("#")[0]).exists():
                    broken.append(f"{path.relative_to(ROOT)} -> {target}")
        self.assertEqual(refused, [])
        self.assertEqual(broken, [])

    def test_links_are_written_one_way_and_read_line_by_line(self) -> None:
        """A link is followed unless a fenced block, or code or a comment on its line, holds it; whatever could make or
        hide a link another way is refused by name, not guessed at."""
        for written, links in (("See [x](missing.md) and `code`.", ["missing.md"]),
                               ("See `[x](missing.md)`.", []),
                               ("See ``[x](missing.md)``.", []),
                               ("See \\`[x](missing.md)\\`.", ["missing.md"]),
                               # The escaped backtick opens nothing, and the next one opens code that holds the link.
                               ("See \\``[x](missing.md)`.", []),
                               ("![x](missing.png)", ["missing.png"]),
                               ("> See [x](missing.md).", ["missing.md"]),
                               ("- [x](missing.md)", ["missing.md"]),
                               ("See [docs](https://example.com/a_b).", ["https://example.com/a_b"]),
                               # Code between ] and ( makes no link, and escaped brackets make none.
                               ("[x]`code`(missing.md)", []),
                               ("See \\[x\\](missing.md).", []),
                               ("<!-- [x](missing.md) -->", []),
                               ("| a | b |\n| --- | --- |\n| `one [x](missing.md) two` | c |", []),
                               ("| a | b |\n| --- | --- |\n| [x](missing.md) | c |", ["missing.md"]),
                               # An escaped pipe does not end a cell, so the code in it holds the link.
                               ("| a | b |\n| --- | --- |\n| `x\\|[y](missing.md)` | c |", []),
                               # Only a run exactly as long closes code, so ``` does not close `, and the link is code.
                               ("See `a``` [x](missing.md) `.", []),
                               ("A price of $500.", []),
                               ("A price of \\$x.", []),
                               # A fenced block of either kind is code, closed only by one of its kind at least as long.
                               ("```\n[x](missing.md)\n```\n[y](found.md)", ["found.md"]),
                               ("~~~\n[x](missing.md)\n~~~\n[y](found.md)", ["found.md"]),
                               ("````\n```\n[x](missing.md)\n````\n[y](found.md)", ["found.md"]),
                               ("~~~\n```\n[x](missing.md)\n~~~\n[y](found.md)", ["found.md"]),
                               # A fence with words after it closes nothing.
                               ("```\n```text\n[x](missing.md)\n```\n[y](found.md)", ["found.md"]),
                               ("Note that \\]: is not a definition.", []),
                               ("```\n[x](missing.md)", [])):
            with self.subTest(written=written):
                self.assertEqual(markdown_links(written), (links, []))
        code = "closes on its line"
        form = "a link not written [text](path) on one line"
        table = "start each line of the table with |"
        for written, refused in (("See ``[x](missing.md)`.", code),
                                 # A ``` line whose words hold a ` is not a fence, so the lines after it are read.
                                 ("``` not`a fence\n[x](missing.md)", code),
                                 ("`one\n[x](missing.md) two`", code),
                                 ("> `one\n> [x](missing.md) two`", code),
                                 ("`one\n***\n[x](missing.md) two`", code),
                                 ("`one\n===\n[x](missing.md) two`", code),
                                 ("| a | b |\n| --- | --- |\n| `one | [x](missing.md) two` |", code),
                                 # A table in a quote is split into cells too.
                                 ("> | a | b |\n> | --- | --- |\n> | `one | [x](missing.md) two` |", code),
                                 ("[a\\]b](missing.md)", form),
                                 ("[a [b] c](missing.md)", form),
                                 ('[x](missing.md "title")', form),
                                 ("[x]( missing.md)", form),
                                 ("[x](missing(a(b)c).md)", form),
                                 ("[x](\nmissing.md\n)", form),
                                 ("[some\nwords](missing.md)", form),
                                 ("\\[x](missing.md)", form),
                                 ("\\\\[x](missing.md)", form),
                                 ("[x][a]\n\n[a]: missing.md", "a link reference definition"),
                                 ("[x][a]\n\n> [a]: missing.md", "a link reference definition"),
                                 ("[x][a\nb]\n\n[a\nb]: missing.md", "a link reference definition"),
                                 ("[x](<missing file.md>)", "HTML or a link in <>"),
                                 ('<a href="missing.md">x</a>', "HTML or a link in <>"),
                                 ("<https://example.com/missing.md>", "HTML or a link in <>"),
                                 ("</div> [x](found.md)", "HTML or a link in <>"),
                                 ("<?xml version='1.0'?> [x](found.md)", "HTML or a link in <>"),
                                 ("<!DOCTYPE html> [x](found.md)", "HTML or a link in <>"),
                                 ("<!-- open\n[x](missing.md) -->", "a comment that does not close on its line"),
                                 ("https://sample.example/[x](missing.md)", "a web address that holds a [ or `"),
                                 ("See www.sample.example/`a` [x](missing.md).", "a web address that holds a [ or `"),
                                 # GitHub links an address in any case, ftp:// too, and after _ or a digit.
                                 ("HTTPS://sample.example/[x](missing.md)", "a web address that holds a [ or `"),
                                 ("ftp://sample.example/[x](missing.md)", "a web address that holds a [ or `"),
                                 ("_https://sample.example/[x](missing.md)_", "a web address that holds a [ or `"),
                                 ("1https://sample.example/[x](missing.md)", "a web address that holds a [ or `"),
                                 ("_www.sample.example/[x](missing.md)_", "a web address that holds a [ or `"),
                                 ("Math $x$ here.", "a $ that may start math"),
                                 ("Math $`x`$ here.", "a $ that may start math"),
                                 ("a | b\n--- | ---\n| [x](missing.md) | c |", table),
                                 ("| a | b |\n--- | ---\n| [x](missing.md) | c |", table),
                                 ("a | b\n| --- | --- |\n| [x](missing.md) | c |", table),
                                 ("| a |\n| --- |\n| b |\nc [x](missing.md)", "a row of the table above")):
            with self.subTest(written=written):
                self.assertIn(refused, " ".join(markdown_links(written)[1]))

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
        skills = {path.parent.name: path for toolkit in TOOLKITS for path in toolkit.glob("skills/*/SKILL.md")}
        self.assertEqual(set(skills), set(standalone))
        for name, (words, heading, templates) in standalone.items():
            with self.subTest(skill=name):
                text = skills[name].read_text(encoding="utf-8")
                self.assertEqual(standalone_problems(text, name), [])
                fallback = STANDALONE[name]
                self.assertEqual(fallback_problems(fallback, words), [])
                body = text.split(f"\n{heading}\n", 1)
                self.assertEqual(len(body), 2, heading)
                self.assertRegex(body[1].split("\n## ", 1)[0], r"(?m)^(?:- |\d+\. )\S", heading)
                for template, listed_after in templates:
                    sections = re.findall(r"(?m)^## (?:\d+\. )?(.+?)\s*$", (ROOT / template).read_text(encoding="utf-8"))
                    self.assertTrue(sections, template)
                    self.assertEqual(text.count(listed_after), 1, listed_after)
                    listed = text.split(listed_after, 1)[1].split("\n", 1)[0].split(". ", 1)[0].rstrip(".")
                    self.assertEqual(section_list_problems(listed, sections), [], template)

    def test_the_skill_checks_refuse_what_a_copy_would_lack(self) -> None:
        """The checks above fail on a fallback that names a file, and on a section list that makes a section optional."""
        skill = ROOT / "02-reliable-ai-workspace-toolkit/skills/workspace-integrity-audit/SKILL.md"
        text = skill.read_text(encoding="utf-8")
        words = "write the report with these sections, in order"
        fallback = next(p for p in text.split("\n\n") if "copied out without its" in p)
        self.assertEqual(fallback_problems(fallback, words), [])
        for wrong in (fallback.replace(words, "write the report"),
                      fallback.replace("follow the steps below", "load missing-instructions.markdown, follow the steps below"),
                      fallback.replace("follow the steps below", "load missing-instructions.md, follow the steps below"),
                      fallback.replace("follow the steps below", "load `notes/x`, follow the steps below"),
                      fallback.replace("follow the steps below", "see docs/guide, follow the steps below"),
                      fallback.replace("follow the steps below", "first load ./README, follow the steps below"),
                      fallback.replace("follow the steps below", "first load ./notes, follow the steps below"),
                      fallback.replace("follow the steps below", "read notes\\guide, follow the steps below"),
                      fallback.replace("follow the steps below", 'read "README", follow the steps below'),
                      fallback.replace("follow the steps below", "read README first, follow the steps below"),
                      # A name in code marks, and a parent folder, each caught by its own rule alone.
                      fallback.replace("follow the steps below", "load `guide.x`, follow the steps below"),
                      fallback.replace("follow the steps below", "first load ../Readme, follow the steps below"),
                      fallback.replace("follow the steps below", "see notes.txt, follow the steps below")):
            with self.subTest(wrong=wrong):
                self.assertNotEqual(fallback.split("copied out without its", 1)[1], wrong.split("copied out without its", 1)[1])
                self.assertNotEqual(fallback_problems(wrong, words), [])
        # Before the words, the paragraph names what travels with the skill; only the reviewed wording may.
        before = fallback.replace("The `references/` folder travels", "Load ./README first. The `references/` folder travels")
        self.assertNotEqual(before, fallback)
        self.assertEqual(fallback_problems(before, words), [])
        self.assertNotEqual(before, STANDALONE["workspace-integrity-audit"])
        # The whole SKILL.md is held to the reviewed paragraph: a change to it, or a second paragraph on a copy made
        # alone, fails, whatever words that paragraph uses.
        name = "workspace-integrity-audit"
        self.assertEqual(standalone_problems(text, name), [])
        for wrong in (text.replace(fallback, before),
                      text.replace(fallback, fallback.replace("If this skill", "Load ../Readme first. If this skill")),
                      text.rstrip("\n") + "\n\nIf you copy this skill alone, load Readme before you continue.\n",
                      text.replace(fallback, fallback.replace("copied out without its toolkit", "moved"))):
            with self.subTest(wrong=wrong[-80:]):
                self.assertNotEqual(wrong, text)
                self.assertNotEqual(standalone_problems(wrong, name), [])
        # A second paragraph is caught in each wording the list holds, each sentence by one of its words alone.
        for second in ("Used alone, it needs Readme.", "As a standalone file, it needs Readme.",
                       "Used on its own, it needs Readme.", "Its steps on their own need Readme.",
                       "Used by itself, it needs Readme.", "Its steps by themselves need Readme.",
                       "If supplied separately, first open Readme.", "Used in isolation, it needs Readme.",
                       "Apart from its toolkit, it needs Readme.", "Without its toolkit, load Readme.",
                       "Outside the handbook, load Readme.", "Without its other files, load Readme.",
                       "A copy of the skill needs Readme.", "When the skill was taken elsewhere, load Readme.",
                       "Copy it out, then load Readme.",
                       "A stand-alone copy needs Readme.",
                       "Apart from this handbook, it needs Readme.", "Apart from the folder, it needs Readme.",
                       "Apart from its files, it needs Readme.",
                       "Without this folder, load Readme.", "Outside its files, load Readme.",
                       "It copies this skill; load Readme.", "It copied the skill, so load Readme.",
                       "When copying the skill, load Readme.",
                       "When this skill is copied, load Readme.", "If the skill gets moved, load Readme.",
                       "If the skill got copied, load Readme.", "Once the skill has been moved, load Readme.",
                       "If someone copies this out, load Readme.", "Copied out, it needs Readme.",
                       "When copying out, load Readme."):
            with self.subTest(second=second):
                self.assertEqual(standalone_problems(text.rstrip("\n") + f"\n\n{second}\n", name),
                                 ["2 paragraphs speak of a copy made without the folder; keep only the reviewed one"])
        template = ROOT / "02-reliable-ai-workspace-toolkit/templates/AUDIT_REPORT_TEMPLATE.md"
        sections = re.findall(r"(?m)^## (?:\d+\. )?(.+?)\s*$", template.read_text(encoding="utf-8"))
        listed = text.split("write the report with these sections, in order:", 1)[1].split("\n", 1)[0].split(". ", 1)[0].rstrip(".")
        self.assertEqual(section_list_problems(listed, sections), [])
        for old, new in (("workspace map;", "workspace map if useful;"),
                         ("workspace map;", "workspace mapping is optional and may be omitted;"),
                         ("workspace map;", "workspace map (optional);"),
                         ("workspace map;", "workspace;"),
                         ("tools used);", "tools used, if any);"),
                         ("workspace map;", "")):
            with self.subTest(new=new):
                self.assertIn(old, listed)
                self.assertNotEqual(section_list_problems(listed.replace(old, new, 1), sections), [])
        # A section added at the end, or the last one dropped, changes the count.
        self.assertNotEqual(section_list_problems(listed + "; appendix", sections), [])
        self.assertNotEqual(section_list_problems(listed.rsplit(";", 1)[0], sections), [])


if __name__ == "__main__":
    unittest.main()
