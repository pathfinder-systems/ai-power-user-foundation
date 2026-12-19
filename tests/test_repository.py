"""Consistency checks across the repository: editions, licenses, routes, and examples.

Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import json
import posixpath
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
# A link's path as this repository writes one, [text](path): no space, parenthesis, angle bracket, quote, ampersand,
# or backslash in it, and no title after it. Every ]( is read as the start of one (see markdown_links).
LINK_PATH = re.compile(r"\]\(([^\s()<>\"'&\\]+)\)")
# HTML that links to a file or shows one: href, src, and srcset, which lists the files a picture may show.
HTML_LINK = re.compile(r"(?i)\b(?:href|src|srcset)\s*=")
# The path the docs show the link form with, as an example of it, `[text](path)`, in code, and the files that show
# it; no file here is named path, so anywhere else, and outside code there, it is a broken link.
EXAMPLE_PATH = "path"
EXAMPLE_FILES = {"CHANGELOG.md", "worked-example/README.md"}
# A web address, which is not followed: http:// or https://, in ASCII letters of any case. Any other scheme, such as
# git+ssh: or file:, is followed as a path, so it names a file here or is broken, and so is a letter outside ASCII
# that Python would match to one in another case, such as the long s in place of s.
WEB = re.compile(r"https?://", re.IGNORECASE | re.ASCII)
CODE_RE = re.compile(r"`([^`\n]+)`")
# The names GitHub shows a file as Markdown by, in any case; the files here are .md only.
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdown", ".mkdn", ".mkd", ".mdwn", ".mdtxt", ".mdtext"}


class Link(str):
    """A link's path as written, and whether it is shown as an example: in a code span that holds the link and nothing
    else, written `[text](path)`, which GitHub shows as written, read on its line and in its paragraph alike."""
    example = False


def paragraphs(lines: list[str]) -> list[tuple[str, int]]:
    """For each line, (its paragraph, the lines up to the next blank one, joined, and where the line starts in it), so
    a code span is read across the lines of a paragraph, as Markdown reads it."""
    found: list[tuple[str, int]] = []
    group: list[str] = []
    for line in lines + [""]:
        if line.strip():
            group.append(line)
            continue
        joined, at = "\n".join(group), 0
        for member in group:
            found.append((joined, at))
            at += len(member) + 1
        if len(found) < len(lines):
            found.append(("", 0))
        group = []
    return found[:len(lines)]


def example_span(text: str, spans: list[tuple[int, int]], opener: int, end: int) -> bool:
    """Whether a code span in text holds the link whose ]( is at opener and whose path ends at end, and nothing else,
    written `[text](path)` between single backticks."""
    return any(start < opener and end == close - 1 and re.fullmatch(r"`\[[^\[\]`|]*\]\([^()`|]*\)`", text[start:close])
               for start, close in spans)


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


def code_spans(line: str) -> list[tuple[int, int]]:
    """(start, end) of each code span on a line, its backticks included, read left to right as Markdown reads them: a
    run of backticks that no backslash escapes opens one, and the next run exactly as long closes it."""
    found, at = [], 0
    while at < len(line):
        if line[at] == "\\":
            at += 2
        elif line[at] == "`":
            ticks = re.match(r"`+", line[at:]).group(0)
            close = re.compile(rf"(?<!`){ticks}(?!`)").search(line, at + len(ticks))
            if close:
                found.append((at, close.end()))
            at = close.end() if close else at + len(ticks)
        else:
            at += 1
    return found


def markdown_links(text: str) -> tuple[list[str], list[str]]:
    """(the path of every ]( in Markdown, what in it is refused, each with its line number).

    The text is not read as Markdown, so nothing can hide a link from this
    check: every ]( on every line, in code, a comment, a quote, a list, or a
    table, is read as the start of a link's path, which must be a plain path
    and ) (see LINK_PATH), and each such path is followed; a link is marked
    as an example only when a code span holds it and nothing else, written
    `[text](path)`, read on its line and across its paragraph alike (see
    broken_links). A ]( followed by
    anything else, a ]:, which may start a link reference definition or a
    footnote, and an href, src, or srcset, which link in HTML, are refused by name, so
    a link can be written here only in the one way this check follows. It may
    follow more than GitHub shows as a link, such as one in code, which must
    then point to a file as well, but never less. Such an attribute is looked
    for in the whole text, since HTML may break a line inside a tag, as in
    <a href and ="path"> on the next line; it is named at its line.
    """
    links, problems = [], []
    lines = text.split("\n")
    held = paragraphs(lines)
    for number, line in enumerate(lines, 1):
        code = code_spans(line)
        paragraph, at = held[number - 1]
        whole = code_spans(paragraph)
        for opener in re.finditer(r"\]\(", line):
            path = LINK_PATH.match(line, opener.start())
            if path:
                link = Link(path.group(1))
                # The example in code is a code span that holds the link and nothing else, `[text](path)`, between
                # single backticks, so no ` elsewhere on the line, which GitHub may read otherwise, decides it; and
                # it is that span read across its paragraph as well, so a ` on a line before it, which may close
                # code just before the link, leaves the link a link.
                link.example = example_span(line, code, opener.start(), path.end()) \
                    and example_span(paragraph, whole, at + opener.start(), at + path.end())
                links.append(link)
            else:
                problems.append(f"{number}: a ]( not followed by a plain path and ), with no space, parenthesis, "
                                f"angle bracket, quote, ampersand, or backslash in the path and no title; write the "
                                f"link as [text](path), in code as well")
        if "]:" in line:
            problems.append(f"{number}: a ]:, which may start a link reference definition or a footnote; write the "
                            f"link as [text](path), or reword the line")
    for html in HTML_LINK.finditer(text):
        problems.append(f"{text.count(chr(10), 0, html.start()) + 1}: an href, src, or srcset, which links in HTML; "
                        f"write the link as [text](path)")
    return links, sorted(problems, key=lambda problem: int(problem.split(":", 1)[0]))


def broken_links(path: Path, links: list[str], tracked: set[str]) -> list[str]:
    """Each link from a Markdown file to a file or folder Git does not track, spelled exactly as Git spells it.

    GitHub serves a repository's files by their names in Git, letter case
    and all, so [x](readme.md) is broken where README.md is the file, though
    Windows would open it. A web address, http:// or https:// in any case, a
    link to a part of the same page, and the example path in the files that
    show the link form with it, in a code span that holds only the link (see
    markdown_links), are not followed; any other scheme,
    such as git+ssh:, is read as a path, and so is broken. The path is read
    without its query and fragment, the ?... and #... after it, so
    missing.md?x=/../README.md names missing.md; a path that starts with /
    starts at the repository's top folder, as GitHub reads it; %2E is read as
    the full stop it stands for, and . and .. segments are resolved, as a
    browser does, so %2E%2E/README.md names the README one folder up, and any
    other % is broken, since this check does not decide which name GitHub
    serves for it; a path that ends in /, or in a . or .. segment, which a
    browser resolves to a path ending in /, names a folder, so README.md/,
    README.md/., and README.md/x/.. are broken; and one with an empty
    segment, //, is broken, since it names no
    file. ../ from a toolkit names the repository's top folder, which is
    there, and .. above that names nothing here.
    """
    broken = []
    source = path.relative_to(ROOT).as_posix()
    for target in links:
        if WEB.match(target) or target.startswith("#") or (
                target == EXAMPLE_PATH and source in EXAMPLE_FILES and getattr(target, "example", False)):
            continue
        local = re.sub("%2[Ee]", ".", re.split(r"[?#]", target, maxsplit=1)[0])
        if local.startswith("/"):
            name = posixpath.normpath(posixpath.join(".", local[1:]))
        else:
            name = posixpath.normpath(posixpath.join(posixpath.dirname(source), local))
        folder = name == "." or any(other.startswith(name + "/") for other in tracked)
        as_folder = local.endswith("/") or local.split("/")[-1] in (".", "..")
        if "//" in local or "%" in local or not (folder if as_folder else folder or name in tracked):
            broken.append(f"{source} -> {target}")
    return broken


def tracked_names() -> set[str]:
    """Every file Git tracks here, by its path as Git spells it, staged files included."""
    return set(subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, encoding="utf-8",
                              check=True).stdout.splitlines())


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


def tracked_markdown(editions: bool = False) -> list[Path]:
    """The Markdown files here, tracked by Git or not, but none in an audits/, releases/, or .git/ folder at any depth
    below this one; the four single-file editions, which repeat their toolkits' files, only with editions. Every file
    on disk is read, so one Git does not track yet is checked before it is added."""
    return sorted(p for p in ROOT.rglob("*.md")
                  if not {"audits", "releases", ".git"} & set(p.relative_to(ROOT).parts[:-1])
                  and (editions or p.name not in EDITIONS))


def misnamed_markdown(root: Path) -> list[str]:
    """Each file below root, but in an audits/, releases/, or .git/ folder, that GitHub shows as Markdown and that is
    not named .md, in that letter case, so the checks here, which read .md files, would not read it."""
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                  if p.is_file() and not {"audits", "releases", ".git"} & set(p.relative_to(root).parts[:-1])
                  and p.suffix.lower() in MARKDOWN_SUFFIXES and p.suffix != ".md")


def link_problems() -> tuple[list[str], list[str]]:
    """(what the Markdown files here, the four editions' included, hold that is refused, each link to a file Git does
    not track); see markdown_links and broken_links."""
    tracked = tracked_names()
    broken, refused = [], []
    for path in tracked_markdown(editions=True):
        links, problems = markdown_links(path.read_text(encoding="utf-8"))
        refused += [f"{path.relative_to(ROOT).as_posix()}:{problem}" for problem in problems]
        broken += broken_links(path, links, tracked)
    return refused, broken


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
        """Every Markdown file's links, the four editions' included, name files Git tracks, spelled as Git spells
        them (see broken_links)."""
        refused, broken = link_problems()
        self.assertEqual(refused, [])
        self.assertEqual(broken, [])

    def test_every_link_is_read_from_the_raw_text(self) -> None:
        """Every ]( is followed, in code, a comment, a quote, a list, or a table alike, so nothing can hide a broken
        link; any other way to write a link is refused by name."""
        for written, links in (("See [x](missing.md) and `code`.", ["missing.md"]),
                               ("See `[x](missing.md)`.", ["missing.md"]),
                               ("![x](missing.png)", ["missing.png"]),
                               ("> See [x](missing.md).", ["missing.md"]),
                               ("- [x](missing.md)", ["missing.md"]),
                               ("[x](a.md) and [y](b.md#part)", ["a.md", "b.md#part"]),
                               ("[x](a.md)b)", ["a.md"]),
                               ("See [docs](https://example.com/a_b?c=d).", ["https://example.com/a_b?c=d"]),
                               ("```\n[x](missing.md)\n```", ["missing.md"]),
                               ("<!-- [x](missing.md) -->", ["missing.md"]),
                               ("    [x](missing.md)", ["missing.md"]),
                               ("[x\\](missing.md)", ["missing.md"]),
                               ("| a | b |\n| --- | --- |\n| `one [x](missing.md) two` | c |", ["missing.md"]),
                               # A fence left open in a list item ends with the item, and the link after it is a link;
                               # read raw, it is followed either way.
                               ("- item\n\n  ~~~\n  sample\n\n[x](missing.md)", ["missing.md"]),
                               ("> ~~~\n> [x](missing.md)\n> ~~~", ["missing.md"]),
                               ("A price of $500, and a note: none.", []),
                               ("myhref=sample and mysrc=sample", [])):
            with self.subTest(written=written):
                self.assertEqual(markdown_links(written), (links, []))
        # Whatever else a line or the text holds, each link in it is followed: an escape, a bracket, a web address,
        # backticks paired or not, on one line or across lines, a comment, a $, a fence of any kind, or a pipe.
        for written in ("\\[x](missing.md)", "[a [x](missing.md)", "a] [x](missing.md)", "a] x](missing.md)",
                        "[a\\]b](missing.md)", "</b> [x](missing.md)", "<b>a</b> [x](missing.md)", "[a\nx](missing.md)",
                        "[](missing.md)", "[x\\\\](missing.md)",
                        "HTTPS://sample.invalid [x](missing.md)", "http://sample.invalid [x](missing.md)",
                        "ftp://sample.invalid [x](missing.md)", "www.sample.invalid [x](missing.md)",
                        "ahttps://sample.invalid [x](missing.md)", "https://sample.invalid< [x](missing.md)",
                        "https://sample.invalid[ [x](missing.md)", "https://sample.invalid` [x](missing.md)",
                        "``a` [x](missing.md)", "`a`` [x](missing.md)", "a ` [x](missing.md)",
                        "<!-- [x](missing.md)", "<? [x](missing.md)", "$ [x](missing.md)", "$1 [x](missing.md)",
                        "a | [x](missing.md)", "a \\| [x](missing.md)",
                        "~~~\n[x](missing.md)\n```", "````\n[x](missing.md)", "``\n[x](missing.md)",
                        "~~~ text\n[x](missing.md)", "```a`\n[x](missing.md)",
                        "`a\n[x](missing.md) b`", "`a\n\n[x](missing.md) b`", "`a\n> [x](missing.md) b`",
                        "`a\n# [x](missing.md) b`", "`a\n~~~ [x](missing.md) b`", "`a\n- [x](missing.md) b`",
                        "`a\n* [x](missing.md) b`", "`a\n1. [x](missing.md) b`", "`a\n| [x](missing.md) b`"):
            with self.subTest(written=written):
                self.assertEqual(markdown_links(written), (["missing.md"], []))
        form = "a ]( not followed by a plain path"
        for written, refused in (('[x](missing.md "title")', form),
                                 ("[x]( missing.md)", form),
                                 ("[x]()", form),
                                 ("[x](missing.md", form),
                                 ("[x](<missing.md>)", form),
                                 ("[x](a<b.md)", form),
                                 ("[x](a>b.md)", form),
                                 ("[x](missing(a).md)", form),
                                 ('[x](a"b.md)', form),
                                 ("[x](a'b.md)", form),
                                 ("[x](READM&#69;.md)", form),
                                 ("[x](https://example.com/?a=1&b=2)", form),
                                 ("[x](a\\b.md)", form),
                                 ("[x](\nmissing.md\n)", form),
                                 ("A ]( alone.", form),
                                 ("[x](missing.md 't')", form),
                                 ("[x](missing.md (t))", form),
                                 ('[x](missing.md "t\\"")', form),
                                 ("[x](missing.md )", form),
                                 ("[x](<missing file.md>)", form),
                                 ("[x][a]\n\n[a]: missing.md", "a ]:"),
                                 ("[a\nb]: missing.md", "a ]:"),
                                 ("[^1]: a note", "a ]:"),
                                 ("   [x]: missing.md", "a ]:"),
                                 ("[x\\]]: missing.md", "a ]:"),
                                 ("[x\\]: missing.md", "a ]:"),
                                 ("[x\\\\]: missing.md", "a ]:"),
                                 ("[x]: <missing.md>", "a ]:"),
                                 ("[x]:missing.md", "a ]:"),
                                 ("[x]:  missing.md", "a ]:"),
                                 ("- [x]: missing.md", "a ]:"),
                                 ("> [x]: missing.md", "a ]:"),
                                 ("# [x]: missing.md", "a ]:"),
                                 ("| [x]: missing.md |", "a ]:"),
                                 ('<a href="missing.md">x</a>', "an href, src, or srcset"),
                                 ('<a href = "missing.md">x</a>', "an href, src, or srcset"),
                                 ("<img SRC='missing.png'>", "an href, src, or srcset"),
                                 ('Text <a href\n="missing.md">x</a>.', "an href, src, or srcset"),
                                 ('Text <a href\n  ="missing.md">x</a>.', "an href, src, or srcset"),
                                 ('Text <img src\n="missing.png">.', "an href, src, or srcset"),
                                 ('<picture><source srcset="missing.png"><img alt="x"></picture>', "an href, src, or srcset"),
                                 ('<img SRCSET = "missing.png 2x">', "an href, src, or srcset")):
            with self.subTest(written=written):
                self.assertIn(refused, " ".join(markdown_links(written)[1]))
        # Each refusal names its line; an href or src split across lines is named at its own line, and the refusals
        # are in the order of their lines.
        self.assertEqual(markdown_links("One.\n\nTwo [x]( y.md).")[1][0][:2], "3:")
        self.assertEqual([problem[:2] for problem in markdown_links('a <a href\n="x.md">\n\n[x]( y.md)\n[a]: b')[1]],
                         ["1:", "4:", "5:"])
        # In the order of their lines as numbers, so line 2 comes before line 10.
        text = "\n".join(["One.", "[x]( y.md)", *["Line."] * 7, "[a]: b"])
        self.assertEqual([problem.split(":", 1)[0] for problem in markdown_links(text)[1]], ["2", "10"])

    def test_a_link_names_a_file_as_git_spells_it(self) -> None:
        """A link must name a file or folder Git tracks, in the same letter case, from the linking file's folder, or
        from the top folder when it starts with /; only a web address is skipped, and the docs' example path in code,
        and nothing else that starts like it."""
        tracked = {"README.md", "docs/guide.md"}
        page = ROOT / "docs" / "page.md"
        for links, broken in ((["../README.md", "guide.md", "guide.md#part", "../docs/", "#part", "https://x.invalid",
                                "HTTPS://x.invalid", "http://x.invalid", "guide.md?plain=1", "../", "..", "?plain=1",
                                # From the top folder, and with . and .. resolved, written or as %2E.
                                "/README.md", "/docs/guide.md", "/", "/docs/", "./guide.md", "../docs/./guide.md",
                                "%2E%2E/README.md", "%2e%2e/docs/guide.md", "%2E/guide.md", "guide%2Emd",
                                "../docs/%2E%2E/README.md"], []),
                              # Any scheme but http and https is read as a path, so it is broken.
                              (["git+ssh://x.invalid"], ["docs/page.md -> git+ssh://x.invalid"]),
                              (["file:///README.md"], ["docs/page.md -> file:///README.md"]),
                              (["ftp://x.invalid"], ["docs/page.md -> ftp://x.invalid"]),
                              (["x:guide.md"], ["docs/page.md -> x:guide.md"]),
                              # From the top folder, a file in this folder is not there, and nothing is above it.
                              (["/guide.md"], ["docs/page.md -> /guide.md"]),
                              (["/../README.md"], ["docs/page.md -> /../README.md"]),
                              (["%2E%2E/%2E%2E/README.md"], ["docs/page.md -> %2E%2E/%2E%2E/README.md"]),
                              (["guide%20.md"], ["docs/page.md -> guide%20.md"]),
                              (["gui%64e.md"], ["docs/page.md -> gui%64e.md"]),
                              (["%2F../README.md"], ["docs/page.md -> %2F../README.md"]),
                              # Not a web address, a query or fragment that hides the path, or a file as a folder.
                              (["missing.md?x=/../guide.md"], ["docs/page.md -> missing.md?x=/../guide.md"]),
                              (["missing.md#/../guide.md"], ["docs/page.md -> missing.md#/../guide.md"]),
                              (["guide.md/"], ["docs/page.md -> guide.md/"]),
                              (["..//README.md"], ["docs/page.md -> ..//README.md"]),
                              (["../docs//guide.md"], ["docs/page.md -> ../docs//guide.md"]),
                              (["1http://x.invalid"], ["docs/page.md -> 1http://x.invalid"]),
                              # A letter outside ASCII is no letter of a scheme, though Python matches the long s to s.
                              ([f"http{chr(0x17F)}://x.invalid/missing.md"],
                               [f"docs/page.md -> http{chr(0x17F)}://x.invalid/missing.md"]),
                              (["httpS://x.invalid"], []),
                              # The docs' example path is followed except in the two files that show the link form.
                              (["path"], ["docs/page.md -> path"]),
                              (["../readme.md"], ["docs/page.md -> ../readme.md"]),
                              (["Guide.md"], ["docs/page.md -> Guide.md"]),
                              (["pathway.md"], ["docs/page.md -> pathway.md"]),
                              (["gui"], ["docs/page.md -> gui"]),
                              (["../missing/"], ["docs/page.md -> ../missing/"]),
                              (["../../outside.md"], ["docs/page.md -> ../../outside.md"])):
            with self.subTest(links=links):
                self.assertEqual(broken_links(page, links, tracked), broken)
        # A % other than %2E is broken even where a file has that name as written, since GitHub may serve another.
        self.assertEqual(broken_links(page, ["a%20b.md", "a%2Eb.md"], {"docs/a%20b.md", "docs/a.b.md"}),
                         ["docs/page.md -> a%20b.md"])
        # The example path is skipped only in code, in the files that show the link form with it.
        for source in EXAMPLE_FILES:
            with self.subTest(source=source):
                links = markdown_links("See `[text](path)` and `[text](pathway)`, and [text](path) outside code.")[0]
                self.assertEqual([link.example for link in links], [True, True, False])
                self.assertEqual(broken_links(ROOT / source, links, tracked),
                                 [f"{source} -> pathway", f"{source} -> path"])
        # Only a code span that holds the link and nothing else, between single backticks, shows it as an example, so
        # a ` that GitHub may read otherwise, in a table cell, an autolink, HTML, or a link's path, decides nothing.
        for written, example in (("`[x](path)`", True), ("See `[text](path)` here.", True),
                                 ("`a [x](path) b`", False), ("`a` [x](path) `b`", False), ("[x](path)`", False),
                                 ("`[x](path)", False), ("``[x](path)``", False), ("````a``` [x](path) `b`", False),
                                 ("\\`[x](path)`", False), ("`` a ` [x](path) ``", False),
                                 ("| `a | [x](path) | b` |", False), ("<https://x.invalid/`a> [x](path) and `end.", False),
                                 ("<span title=\"`\">x</span> [x](path) and `end.", False),
                                 ("`[x](path) `", False), ("` [x](path)`", False), ("`[x|y](path)`", False),
                                 # The span is read across its paragraph too, so a ` on a line before it, which closes
                                 # code just before the link, leaves the link a link; a blank line ends the paragraph.
                                 ("See `before\n`[live](path)`after`", False), ("See `before\n`[live](path)` after", False),
                                 ("See `before`\n`[x](path)` here.", True), ("See `before\n\n`[x](path)` here.", True)):
            with self.subTest(written=written):
                self.assertEqual([link.example for link in markdown_links(written)[0]][-1:], [example])
        # A path that ends in a . or .. segment ends in / once a browser resolves it, so it names a folder.
        for links, broken in ((["../docs/.", "../docs/x/..", ".", "/.", "/docs/%2E", "./"], []),
                              (["guide.md/."], ["docs/page.md -> guide.md/."]),
                              (["guide.md/x/.."], ["docs/page.md -> guide.md/x/.."]),
                              (["guide.md/%2E"], ["docs/page.md -> guide.md/%2E"]),
                              (["/docs/guide.md/."], ["docs/page.md -> /docs/guide.md/."]),
                              (["guide.md/.?plain=1"], ["docs/page.md -> guide.md/.?plain=1"]),
                              (["guide.md/.#part"], ["docs/page.md -> guide.md/.#part"])):
            with self.subTest(links=links):
                self.assertEqual(broken_links(page, links, tracked), broken)

    def test_markdown_is_written_as_md(self) -> None:
        """GitHub shows a file named .markdown, .mdown, .mkd, or .MD, among others, as Markdown, which the link and
        route checks, reading .md files, would not read, so each Markdown file here is named .md."""
        self.assertEqual(misnamed_markdown(ROOT), [])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("a.md", "b.MD", "c.markdown", "d.Mkd", "e.txt", "audits/f.mdown", "g/h.mdtext"):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text("x\n", encoding="utf-8")
            self.assertEqual(misnamed_markdown(root), ["b.MD", "c.markdown", "d.Mkd", "g/h.mdtext"])

    def test_the_link_check_reads_the_editions(self) -> None:
        """The editions repeat their toolkits' files, so the route check passes over them, but every link in them is
        followed like any other."""
        self.assertLessEqual(EDITIONS, {path.name for path in tracked_markdown(editions=True)})
        self.assertFalse(EDITIONS & {path.name for path in tracked_markdown()})

    def test_the_link_check_reads_every_file_on_disk_but_audits_and_releases(self) -> None:
        """In a repository of its own: a file Git tracks and one it does not yet are both read, at any depth; none in
        an audits/, releases/, or .git/ folder is, at any depth, nor in a folder named so above the repository; and a
        broken link in an edition fails the link check, which reads the editions."""
        edition = sorted(EDITIONS)[0]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "releases" / "audits" / "repo"
            files = {"README.md": "[x](kit/guide.md)\n", "kit/guide.md": "Guide.\n", "kit/new.md": "New.\n",
                     f"kit/{edition}": "[x](missing.md)\n", "audits/a.md": "[x](missing.md)\n",
                     "audits/nested/b.md": "[x](missing.md)\n", "kit/audits/c.md": "[x](missing.md)\n",
                     "releases/d.md": "[x](missing.md)\n", "kit/releases/e.md": "[x](missing.md)\n"}
            for name, body in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(body, encoding="utf-8")
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "add", "README.md", "kit/guide.md", f"kit/{edition}"], check=True)
            with mock.patch(f"{__name__}.ROOT", root):
                self.assertEqual(sorted(p.relative_to(root).as_posix() for p in tracked_markdown()),
                                 ["README.md", "kit/guide.md", "kit/new.md"])
                self.assertEqual(sorted(p.relative_to(root).as_posix() for p in tracked_markdown(editions=True)),
                                 sorted(["README.md", f"kit/{edition}", "kit/guide.md", "kit/new.md"]))
                self.assertEqual(link_problems(), ([], [f"kit/{edition} -> missing.md"]))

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
                      # A name in capitals is a file's however short, from four letters.
                      fallback.replace("follow the steps below", "read NOTE first, follow the steps below"),
                      fallback.replace("follow the steps below", "read TASKS first, follow the steps below"),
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
        # Only whole words count, so a paragraph that holds one inside a longer word is not a second one.
        for near in ("Ms. Malone reviewed the steps.", "Its aloneness is by design."):
            with self.subTest(near=near):
                self.assertEqual(standalone_problems(text.rstrip("\n") + f"\n\n{near}\n", name), [])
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
