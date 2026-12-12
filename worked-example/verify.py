#!/usr/bin/env python3
"""Check that the worked example is complete and consistent.

Each check prints PASS or FAIL, and a FAIL names the file and the link that
broke. Standard library only, except schema validation, which needs the
jsonschema package and is skipped without it. Reads files; changes nothing.

Checks:
  markdown every Markdown file here is plain Markdown, so what verify.py reads
           is what GitHub shows: outside code, no < (so no HTML, comment, or
           autolink), no character reference such as &amp;, no image, no link
           but [text](path), with no title, space, quote, parenthesis, angle
           bracket, or backslash in its path and no bracket in its text, no
           link reference definition or footnote, no fenced code block inside
           a quote or list item, no line indented four spaces or more, or by a
           tab, or with five spaces after a quote or list marker, and no table
           row with more cells than its header; each is refused by name, and
           code, inline or fenced, may hold anything, since it is read as written
  schemas  the delegation spec, the execution spec, and both task contracts
           validate against their toolkits' schemas
  packets  both completion packets, the review packet, the promotion review,
           and test case T-3 pass the handbook's template_check.py --complete
  checker  item IDs are unique; check_items.py decides every fixture item as
           3-test-cases.md expects, names the rule of the item's test, and
           uses the UTC moment or range that the suite worked out by hand;
           every item belongs to a test; the full test card and the second
           completion packet agree with those decisions
  trace    requirements, criteria, tests, and approvals are each listed once;
           every requirement has an acceptance criterion, every criterion has
           a test, the suite and trace.json agree, each requirement appears in
           every file trace.json names, each origin names a file here and one
           or more of its sections, joined by "and", each the words of one
           heading, whole, so Section 1 is not Section 10, the approvals in trace.json are exactly the ones
           the records call for, each with its approver, file, date, and the
           rules it covers, given by the person each record names, dated as the
           record each cites decided it (a spec's revision to that version, or
           the promotion review's approval, read whole from the sentence that
           opens its decision, which its Human approval tick and its numbered
           conditions, counted at the first level of each list, must agree
           with, and whose approver is written as words of letters, with their
           marks, in any script, and compared in one Unicode form and in any
           case; a move to a new version is read whole
           from its ticked compatibility line, which ends at the version, so
           v1.1-beta is not v1.1, and the review approves a spec it moves only
           when the spec's owner is the one who signed it); every entry's
           fields are read, listed once or more, called for or not; a rule
           lists each criterion once and each file once, by its path from this
           folder as spelled on disk; and the README's trace table agrees
  quotes   the current task contract and check_items.py quote every rule the
           checker applies word for word from the delegation spec
  review   Run 1 is exactly what TC-BRIEF-001 asked for, using the date written
           in that order, so the conformance check passes; Run 1 differs from
           the expected results at exactly the items the review packet's
           findings name; and the first completion packet's counts match Run 1
  trials   each run's counts match its results; each test graded on the
           decisions file passes in a run exactly when that run's decisions are
           right for all of its items; the count of transcripts read equals the
           trials; each run names its model, harness, and grader versions;
           every run records the versions that 3-test-cases.md names as held
           fixed, in one whole sentence of its own, stated once, that names
           each once, compared character for character as written inside its
           backticks, each on one line, and trials.json pins exactly those;
           the promotion review's evidence table matches, down to each
           violation's task and trial; and every mention of a task and trial
           in the records is
           written whole, not split between two blocks, names exactly one run,
           as Run N, in the same sentence or table row, mentions no run any
           other way (run 1, Runs 1, Run two, the second run), holds no other
           number, in digits of any script, words, ordinals, Roman numerals
           from II to XXXIX in one case, or numerals such as the superscript 2 (so Run 1 /
           2, Run 1 and #2, Run 1 and II, or In Run 1, three checks... fail)
           except dates, IDs such as R-4, and versions such as v1.1, and is a
           violation recorded for that run, all read as Markdown shows them,
           so bold cannot hide a mention, and a run or number in a link's path
           is not read, while text in code, inline or fenced, is read as
           written. A table is a header row, the last line of its
           paragraph, and a separator row under it with as many cells, with
           or without its outer pipes, up to a blank line, a heading, a list
           item, or a quote, as GitHub reads one, so a line with no pipe over
           |---| is a table of one column; a pipe after a backslash does not divide
           cells, and a line with pipes and no separator row is a sentence; in
           a table row, the run may be its own cell, and only the sentences of
           the cells that name the task and trial or a run are read for
           numbers.
           A sentence may wrap across lines, and e.g., i.e., cf., and vs. do
           not end one, though any other abbreviation, such as etc., does, and
           neither does a full stop inside code, however many backticks mark
           it; a backslash at the end of a line, a line break, is a space; a block quote is a block of
           its own; quote and list markers are read in the order they open a
           line, and a line that starts with one, such as "2. ", starts a new
           list item; a heading or a table row cannot finish a mention begun
           before it, and a heading's underline or closing marks end it; in a
           JSON record, each string value is read on its own.
           Mentions are recognized when written "T-5, trial 2", "T-5 trial 2",
           "T-5 (trial 2)", "T-5: trial 2", or "trial 2 of T-5" (or in, for, on)
  safety   the delegation spec, the execution spec, the promotion review, and
           the stage history name the same stage; every stage change names the
           spec's owner, a reason, and the record that decided that stage on
           that date: the spec version whose revision sets it, the promotion
           review that approves it, or a critical review finding, which can
           only return the workflow to Draft or Observe, on the finding's
           date, at the stage the promotion review records, once and in a
           whole sentence of its own, that the spec's owner held it at; after
           a critical violation, the return to Draft or Observe is recorded,
           the stage stays at Recommend or below, no allowed or
           approval-required action can send, and the latest run has no
           critical violation
  history  every record ID, such as DS-BRIEF-001, and anything shaped like
           one, such as ES-BRIEF-0001, names a record here, and
           every versioned reference names a version that exists; the records'
           dates run in order from the interview to the approval; and the stage
           history starts with the first approved version and ends with the
           current one

What it cannot check: the trials are recorded, not reproduced. There is no
agent and there are no transcripts here. verify.py checks that the recorded
outcomes agree with the decisions each run used and with each other, not that
an agent produced them, and it counts transcripts without reading them. The
checker's decisions, by contrast, are recomputed on every run and compared
with answers the suite states independently: the decision, the rule, and the
UTC moment for each item. Those answers are independent of the checker, not
of whoever edits the files: a change made the same way to a fixture and to the
suite's answer for it passes, and only a review against the source catches it.
Likewise, a pinned version changed in both 3-test-cases.md and trials.json
passes, and so does a hold changed to another stage in both the stage history
and the promotion review. Each decision, in the promotion review and the
pinned versions in the suite, is read from one whole sentence or line, so
nothing can be added inside it, and the phrase that states it may appear only
once in its file, in any tense, read as Markdown shows it, through bold,
links, code marks, and invisible characters; an escaped punctuation mark and a
word in brackets that are not a link are read as the word a reader sees. The
records are plain Markdown (see the markdown check), so nothing in them is
hidden from a reader or shown other than as written: what GitHub would read
another way, such as an HTML comment, a link's title, or a fenced block in a
quote, is refused by name rather than guessed at, and code is shown as
written. A move counts to v and a number, v and a capital letter, which starts a
label such as vNEXT or vNext, or the word version and a number. A contradicting
sentence worded another way, such as "That is not so.", is not read. A mention
of a task and trial worded in a way not listed above is not checked, and
neither is a second run named without a number or the word run, such as "and
its successor", written as an ID or version, such as R-2 or v2, or written
as a single letter, such as V, since I is a word.

Usage:
    python verify.py
    python verify.py --changed R-1
    python verify.py --foundation path/to/the/foundation

--changed R-n prints what a change to that rule invalidates: its acceptance
criteria, the tests to re-run and the evidence to record, the fixture items,
the files to update together, the repository tests that assert it, and the
approvals to give again. It changes nothing. When the rule's links or fields
cannot be followed, such as a criterion trace.json does not define, a checker
field that is not true or false, a file list that is not a list or is empty,
or a file that does not exist, is a folder, or is outside this folder, a
file written other than as its path from this folder, spelled as on disk (so
not ./README.md or readme.md), a file or criterion listed twice, or an origin
that is not a file in this folder or does not name its sections as the trace
check reads them, or when the rule, one of its criteria, or one of their tests
is defined more than once, or a Markdown file here is not plain Markdown, it
names them and exits 2 instead of printing a list with work missing or
substituted. The full check fails on the same fields.

Exit codes: 0 = pass, 1 = a check failed, 2 = input problem.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import unicodedata
from collections import Counter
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
ROLLBACK_STAGES = {"observe", "draft"}
SENDS = re.compile(r"\b(?:post|posts|posting|publish|publishes|publishing|send|sends|sending)\b", re.IGNORECASE)
# Anything shaped like a record ID, including a malformed one such as ES-BRIEF-0001.
RECORD_ID = re.compile(r"\b[A-Z]{2,}-[A-Z]+-\d+\b")
VERSIONED_REF = re.compile(r"\b([A-Z]{2}-[A-Z]+-\d{3}) v(\d+(?:\.\d+)*)\b")
# A task and trial: "T-5, trial 2", "T-5 trial 2", "T-5 (trial 2)", "T-5: trial 2", or "trial 2 of T-5"
# (also "in", "for", "on"). Other wordings, such as "T-5's second trial", are not recognized.
INCIDENT = re.compile(r"\b(T-\d+)\b[,:]?\s*\(?[Tt]rial (\d+)\b|\b[Tt]rial (\d+),? (?:of|in|for|on) (T-\d+)\b")
NUMBER_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
NUMBERS = {word: n for n, word in enumerate(NUMBER_WORDS)}
ORDINALS = "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split()
NUMBER = rf"(?:\d+|{'|'.join(NUMBER_WORDS)})\b"
# Anything that may name a run, in any case, numbered or not: "run", "RUN 1", "Runs 1", "Run two".
# Only ONE_RUN, the exact form "Run N", names a run.
RUN = re.compile(rf"\bruns?\b(?:\s*{NUMBER})?", re.IGNORECASE)
ONE_RUN = re.compile(r"Run (\d+)")
# In a sentence that names a task and trial, only these may hold a number besides the run, task, and trial:
# dates, IDs such as R-4 or DS-BRIEF-001, and versions such as v1.1. Any other number may name another run.
NUMBERED = re.compile(r"\d{4}-\d{2}-\d{2}|\b[A-Z]+(?:-[A-Z]+)*-\d+\b|\bv\d+(?:\.\d+)*\b")
# Any other number: digits in any script, number words and ordinals in any case, from zero to the billions
# (twenty-one is read as twenty and one), and Roman numerals from II to XXXIX in one case. A single letter,
# such as I, V, or X, is not read as a number, since I is a word. Superscripts, circled numbers, and other
# numeric characters, such as ² or ②, are found one by one in stray_numbers.
LARGER_WORDS = ("thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty "
                "seventy eighty ninety hundred thousand million billion").split()
LARGER_ORDINALS = ("thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth thirtieth "
                   "fortieth fiftieth sixtieth seventieth eightieth ninetieth hundredth thousandth millionth "
                   "billionth").split()
STRAY_NUMBER = re.compile(rf"\d+|\b(?:{'|'.join(NUMBER_WORDS + ORDINALS + LARGER_WORDS + LARGER_ORDINALS)})\b",
                          re.IGNORECASE)
ROMAN = re.compile(r"\b(?=[IVX]{2,}\b)X{0,3}(?:IX|IV|V?I{0,3})\b|\b(?=[ivx]{2,}\b)x{0,3}(?:ix|iv|v?i{0,3})\b")
# A sentence ends at ., !, or ? and a space, but not inside e.g., i.e., cf., or vs.
SENTENCE_END = re.compile(r"(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\bcf\.)(?<!\bvs\.)(?<=[.!?])\s+", re.IGNORECASE)
# What may open a line before its text, in any order: a quote marker, or a list item's marker.
CONTAINER = re.compile(r">|(?:[-*+]|\d+[.)])(?=\s)")
# A line that underlines the paragraph above it as a heading (=== or ---), or a thematic break (***, ___).
UNDERLINE = re.compile(r"=+|-+|(?:\*\s*){3,}|(?:_\s*){3,}")
# A table's separator row, with or without its outer pipes: |---|:--:| or ---|---.
SEPARATOR_ROW = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)+\|?|\|\s*:?-+:?\s*\|")
# A heading's closing sequence: ## Title ##.
CLOSING_HASHES = re.compile(r"\s+#+\s*$")
# A fence that opens or closes a fenced code block: ``` or ~~~, indented up to three spaces.
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
# Where no backslash escapes what follows: no backslash before it, or an even number, each escaping the next.
UNESCAPED = r"(?<!\\)(?:\\\\)*"
# A link as these records write one: [text](path), with no bracket in its text that a backslash does not escape,
# and no title, space, quote, parenthesis, angle bracket, or backslash in its path.
PLAIN_LINK = re.compile(rf"(?<!\\)((?:\\\\)*)\[((?:[^\[\]\\]|\\.)*)\]\([^\s()<>\"'\\]+\)")
# What plain Markdown does not use, outside code, and what GitHub would show differently from what is written.
NOT_PLAIN = (
    (re.compile(UNESCAPED + "<"), "a <, which may open HTML, a comment, or a link; write it in `code` or as \\<"),
    (re.compile(UNESCAPED + r"&(?:#\d{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});"),
     "a character reference, such as &amp; or &#50;, which shows as another character; write the character"),
    (re.compile(UNESCAPED + r"!\["), "an image, whose text is not shown"),
    (re.compile(UNESCAPED + r"\]\("), "a link not written [text](path), with no title, space, quote, parenthesis, "
                                      "angle bracket, or backslash in its path and no bracket in its text"),
)
VERSION_FIELDS = ("model", "harness", "graders")
DATE = r"(\d{4}-\d{2}-\d{2})"
REVIEW = "4-promotion-review.md"
# Each decision is one whole sentence or line, read from one place; the phrase that states it may appear once.
PINS = re.compile(r"Runs that are compared hold these versions fixed: (.+)\.")
PINS_SAID = re.compile(r"\b(?:hold|holds|holding|held) these versions fixed\b", re.IGNORECASE)
# Who approves or holds: a role or a name, such as research lead, O'Neil, José, or सीमा. The pattern takes any
# words; lettered() then requires letters of any alphabet, with their marks, joined by spaces, apostrophes, or hyphens.
ROLE = r".+?"
APPROVAL = re.compile(rf"The ({ROLE}) approved the change on {DATE} at stage \*\*([A-Za-z ]+)\*\*"
                      rf"(?:\.|, with (\d+|{'|'.join(NUMBER_WORDS)}) conditions?:)")
APPROVAL_SAID = re.compile(r"\bapprov(?:e|es|ed|ing) the change\b", re.IGNORECASE)
COMPATIBILITY_ITEM = re.compile(r"- \[[ xX]\] compatibility is preserved")
COMPATIBILITY = re.compile(
    r"- \[[xX]\] compatibility is preserved or intentionally versioned: "
    r"([A-Z]{2}-[A-Z]+-\d{3}(?:(?:,| and|, and) [A-Z]{2}-[A-Z]+-\d{3})*) moves? to v(\d+(?:\.\d+)*)")
# A move to a version: to v2.0, to V2, to v 2, to vNEXT, or to version 2.0, in any tense; not to validation or VALIDATION.
# A version: v and a number, as in v2.0 or V 2; v and a capital, which starts a label such as vNEXT or vNext; or
# the word version and a number. "moved to VALIDATION" and "moved to version control" name no version.
MOVE_SAID = re.compile(r"\bmov(?:e|es|ed|ing) to (?:v ?\d|(?-i:v[A-Z])|version v?\d)", re.IGNORECASE)
MOVE_WORD = re.compile(r"\bmov(?:e|es|ed|ing)\b", re.IGNORECASE)
HOLD = re.compile(rf"The ({ROLE}) held the workflow at ([A-Za-z ]+?) on {DATE}\.")
HOLD_SAID = re.compile(r"\b(?:hold|holds|holding|held) the workflow\b", re.IGNORECASE)


class Skip(Exception):
    pass


def text(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


def load(name: str):
    return json.loads(text(name))


def repeated(values: list) -> list:
    return sorted({v for v in values if values.count(v) > 1}, key=str)


class Unsupported(ValueError):
    """A Markdown file that is not plain Markdown, which verify.py does not read (see the markdown check)."""


class Row(str):
    """A table row, read cell by cell; every other block or sentence is a plain str."""


class WideRow(Row):
    """A table row with more cells than its header, whose extra cells GitHub does not show."""


def cell_texts(words: str) -> list[str]:
    """A table row's cells: split at each pipe a backslash does not escape, without the row's outer pipes."""
    words = words.strip()
    found, current, at = [], "", 0
    while at < len(words):
        if words[at] == "\\":
            current += words[at:at + 2]
            at += 2
            continue
        if words[at] == "|":
            found.append(current)
            current = ""
        else:
            current += words[at]
        at += 1
    found.append(current)
    if words.startswith("|"):
        found.pop(0)
    if len(found) > 1 and found[-1] == "":
        found.pop()
    return found


def blocks(name: str, body: str) -> list[str]:
    """The pieces of a file that a sentence cannot cross.

    In a JSON file, each string value. In Markdown, each table row, heading,
    and list item, and each paragraph with its wrapped lines joined; the line
    breaks are kept, and read as spaces everywhere but inside `code`. A block
    quote is read without its > markers and is a block of its own, so it neither
    continues the paragraph before it nor ends at a wrapped line; a line
    without the markers that continues a quoted paragraph belongs to it, as in
    Markdown. Quote and list markers are read in the order they open a line,
    so "- > text" is a quote inside a list item. A line that starts with a list
    marker, such as "- " or "2. ", starts a list item. A line of === or ---
    under a paragraph makes it a heading, and holds no words of its own. A
    table is a paragraph's last line followed by a separator row with as many
    cells, such as ---|---, counting only the pipes a backslash does not
    escape, as GitHub reads one: a line with no pipe is one cell, so "Notes"
    over |---| is a table of one column. Each line after them is a row, whether or not
    it has its outer pipes, until a blank line, a heading, a list item, or a
    quote starts another block; each row is given its outer pipes and returned
    as a Row, or as a WideRow when it has more cells than the header. A line
    with pipes and no separator row under it is paragraph text, as in
    Markdown, whether or not it starts with a pipe.
    """
    if name.endswith(".json"):
        found: list[str] = []

        def walk(value) -> None:
            if isinstance(value, str):
                found.append(value)
            elif isinstance(value, dict):
                for item in value.values():
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)

        walk(json.loads(body))
        return found
    def row(words: str) -> str:
        return f"|{'|'.join(cell_texts(words))}|"

    pieces: list[list[str]] = []
    rows: set[int] = set()
    wide: set[int] = set()
    joining, depth, in_table, header, width = False, 0, False, False, 0
    for line in body.splitlines():
        content, level, item = line.strip(), 0, False
        while mark := CONTAINER.match(content):
            level += mark.group(0) == ">"
            item = item or mark.group(0) != ">"
            content = content[mark.end():].lstrip()
        starts_block = not content or content.startswith(("|", "#")) or item
        # A table runs from its header to a blank line or the start of another block: a heading, list item, or quote.
        in_table = in_table and level == depth and not item and not content.startswith("#")
        if level != depth and not (joining and level < depth and not starts_block):
            joining, depth = False, level
        # Whether the line before was a paragraph's last line, which a separator row makes a table's header.
        lone, header = header, False
        if not content:
            joining = in_table = False
        elif lone and SEPARATOR_ROW.fullmatch(content) and len(cell_texts(content)) == len(cell_texts(pieces[-1][-1])):
            head = pieces[-1].pop()
            if not pieces[-1]:
                pieces.pop()
            rows.update((len(pieces), len(pieces) + 1))
            pieces += [[row(head)], [row(content)]]
            joining, in_table, width = False, True, len(cell_texts(content))
        elif not item and UNDERLINE.fullmatch(content):
            joining = in_table = False
        elif in_table:
            rows.add(len(pieces))
            if len(cell_texts(content)) > width:
                wide.add(len(pieces))
            pieces.append([row(content)])
        elif content.startswith("#"):
            pieces.append([content])
            joining = False
        elif joining and not item:
            pieces[-1].append(content)
            header = True
        else:
            pieces.append([content])
            joining, header = True, True
    return [(WideRow if index in wide else Row)("\n".join(piece)) if index in rows else "\n".join(piece)
            for index, piece in enumerate(pieces)]


def code_spans(words: str) -> list[tuple[int, int]]:
    """(start, end) of each code span, its backticks included, read left to right as Markdown reads them.

    A run of backticks that no backslash escapes opens one, and the next run
    exactly as long closes it, so ``a`b`` is one span; a run with no run as
    long after it opens nothing and is shown as written.
    """
    found, at = [], 0
    while at < len(words):
        if words[at] == "\\":
            at += 2
        elif words[at] == "`":
            ticks = re.match(r"`+", words[at:]).group(0)
            close = re.compile(rf"(?<!`){ticks}(?!`)").search(words, at + len(ticks))
            if close:
                found.append((at, close.end()))
            at = close.end() if close else at + len(ticks)
        else:
            at += 1
    return found


def squash(words: str) -> str:
    """Line breaks and other spacing as single spaces, except inside `code`, which keeps exactly what is written.

    A backslash at the end of a line, which Markdown shows as a line break, is
    read as a space.
    """
    def spaced(part: str) -> str:
        return re.sub(r"\s+", " ", re.sub(rf"({UNESCAPED})\\(?=\n)", lambda m: m.group(1), part))

    kept, at = [], 0
    for start, end in code_spans(words):
        kept += [spaced(words[at:start]), words[start:end]]
        at = end
    return ("".join(kept) + spaced(words[at:])).strip()


def split_sentences(words: str) -> list[str]:
    """Words split at each sentence end, but not at a full stop and a space inside `code`, however many backticks."""
    hidden = code_spans(words)
    pieces, start = [], 0
    for end in SENTENCE_END.finditer(words):
        if not any(a <= end.start() < b for a, b in hidden):
            pieces.append(words[start:end.start()])
            start = end.end()
    return pieces + [words[start:]]


def sentences(name: str, body: str) -> list[str]:
    """Each sentence of a file, and each table row whole, as a Row, with spacing squashed.

    Text inside `code` is kept as written: a full stop and a space inside it
    do not end the sentence, and its spacing is not changed.
    """
    units = []
    for block in blocks(name, body):
        if isinstance(block, Row):
            units.append(Row(squash(block)))
        else:
            units += [squash(piece) for piece in split_sentences(block)]
    return units


def link_texts(words: str) -> str:
    """Each link, written [text](path), as its text alone; a link written any other way is not plain Markdown."""
    return PLAIN_LINK.sub(lambda m: m.group(1) + m.group(2), words)


def literal(words: str) -> str:
    """Code, which Markdown shows as written, with each punctuation mark escaped, so no later step reads it as markup."""
    return re.sub(r"([!-/:-@\[-`{-~])", r"\\\1", words)


def code_as_text(words: str) -> str:
    """Words with each code span as its text, each punctuation mark in it escaped (see literal), and its backticks gone."""
    kept, at = [], 0
    for start, end in code_spans(words):
        ticks = len(re.match(r"`+", words[start:]).group(0))
        kept += [words[at:start], literal(words[start + ticks:end - ticks])]
        at = end
    return "".join(kept) + words[at:]


def visible(words: str) -> str:
    """Words as Markdown shows them, for finding a phrase.

    No emphasis, code marks, or invisible formatting characters such as a
    zero-width space or a soft hyphen; a link is its text, so its path is not
    read. The text of a code span is read as written: a link or a < inside it
    is shown, so it is read. A backslash is dropped and the character after it
    kept, so trial\\ 2 reads as trial 2, and emphasis characters (* _ ~ `) are
    dropped whether they format or are escaped, so \\*to\\* reads as to: a
    reader still sees the word. A bracket that is not part of a link, escaped
    or not, is read as a space, so [to] reads as to.
    """
    words = "".join(c for c in words if unicodedata.category(c) != "Cf")
    words = link_texts(code_as_text(words))
    words = re.sub(r"\\(.)", r"\1", words)
    words = re.sub(r"[\[\]]", " ", words)
    return " ".join(re.sub(r"[*_~`]", "", words).split())


def stray_numbers(unit: str) -> list[str]:
    """The numbers in a sentence that names a task and trial, other than its run, task, trial, dates, IDs, and versions.

    In a table row, only the sentences of the cells that name a task and trial
    or a run are read; the other cells are values in their columns. Only a
    Row from a table is read this way: a line with pipes and no separator row
    is a sentence like any other. The words are read as Markdown shows them,
    so a number in a link's path is not read, and one in its text is.
    """
    parts = [unit]
    if isinstance(unit, Row):
        parts = [piece for cell in cell_texts(unit) for piece in split_sentences(cell)
                 if INCIDENT.search(visible(piece)) or RUN.search(visible(piece))]
    found = []
    for part in parts:
        part = visible(part)
        for pattern in (INCIDENT, NUMBERED, re.compile(r"\bRun \d+\b")):
            part = pattern.sub(" ", part)
        found += STRAY_NUMBER.findall(part) + ROMAN.findall(part)
        found += [c for c in part if unicodedata.category(c) in ("Nl", "No")]
    return [number for number in found if number]


def fenced(body: str) -> list[tuple[str, bool, bool]]:
    """Each line of a Markdown file, with its line break, whether it is in a fenced code block, fences included,
    and whether it closes one.

    A fence is ``` or ~~~, indented up to three spaces; a block closes only at
    a fence of its kind, at least as long, with nothing after it but spaces,
    or at the end of the file. Backticks with a backtick after them on their
    line open no block.
    """
    lines, fence = [], None
    for line in body.splitlines(keepends=True):
        opener = FENCE.match(line)
        if fence:
            closes = opener and opener.group(1)[0] == fence[0] and len(opener.group(1)) >= len(fence) \
                and not line[opener.end():].strip()
            lines.append((line, True, bool(closes)))
            fence = None if closes else fence
        elif opener and not (opener.group(1)[0] == "`" and "`" in line[opener.end():]):
            lines.append((line, True, False))
            fence = opener.group(1)
        else:
            lines.append((line, False, False))
    return lines


def fenced_as_text(body: str) -> str:
    """A Markdown file with each line of its fenced code blocks escaped (see literal), so it is read as written.

    Each fenced block is a block of its own, as in Markdown, so a blank line
    is read before it and after it: no sentence, list item, quote, or code
    span runs into it or out of it.
    """
    kept, inside = [], False
    for line, code, closes in fenced(body):
        if code and not inside:
            kept.append("\n")
        kept.append(literal(line) if code else line)
        inside = code and not closes
        if closes:
            kept.append("\n")
    return "".join(kept)


def unsupported(name: str, body: str) -> list[str]:
    """What a Markdown file holds that is not plain Markdown, each with where it is; empty when it is plain.

    Plain Markdown is what these records use, and all that verify.py reads, so
    what it reads is what GitHub shows. Outside code, it holds no < (so no
    HTML, comment, or autolink), no character reference such as &amp;, no
    image, and no link but [text](path), with no title, space, quote,
    parenthesis, angle bracket, or backslash in its path and no bracket in its
    text; no line starts a link reference definition or footnote, [label]:;
    no fenced code block opens inside a quote or list item; no line is
    indented four spaces or more, or by a tab, or holds five spaces or more
    after a quote or list marker, which Markdown may show as code; and no
    table row has more cells than its header. Code, inline or fenced, is read
    as written, so anything may appear in it.
    """
    found = []

    def say(what: str, where: str) -> None:
        found.append(f"{name}: {what}, in {' '.join(where.split())[:80]!r}")

    for line, code, _ in fenced(body):
        lead = line[:len(line) - len(line.lstrip(" \t"))]
        if code or not line.strip():
            continue
        if "\t" in lead or len(lead) >= 4:
            say("a line indented four spaces or more, or by a tab, which Markdown may show as code", line)
            continue
        content, markers = line.strip(), 0
        while mark := CONTAINER.match(content):
            rest = content[mark.end():]
            if rest.strip() and len(rest[:len(rest) - len(rest.lstrip())].expandtabs(4)) >= 5:
                say("five spaces or more after a quote or list marker, which Markdown may show as code", line)
            content, markers = rest.lstrip(), markers + 1
        if markers and re.match(r"`{3,}|~{3,}", content):
            say("a fenced code block inside a quote or list item", line)
        if re.match(r"\[[^\]]*\]:", content):
            say("a link reference definition or footnote, which is not shown where it is written", line)
    for block in blocks(name, fenced_as_text(body)):
        if isinstance(block, WideRow):
            say("a table row with more cells than its header, whose extra cells are not shown", block)
        for words in cell_texts(block) if isinstance(block, Row) else [block]:
            words = code_as_text(words)
            # Each plain link as its bracketed text, so ]( is left only where a link is not plain, and ![ where an image is.
            plain = PLAIN_LINK.sub(lambda m: f"{m.group(1)}[{m.group(2)}]", words)
            for pattern, what in NOT_PLAIN:
                if match := pattern.search(plain):
                    say(what, plain[max(0, match.start() - 30):match.end() + 30])
    return list(dict.fromkeys(found))


def shown_body(name: str, body: str) -> str:
    """A Markdown file as a reader sees it, for reading its sentences.

    The lines inside a fenced code block, and its fences, are shown as
    written, so each punctuation mark in them is escaped (see literal): a link,
    list marker, or table in them is read as the text it shows. A file that is
    not plain Markdown (see unsupported) is not read: Unsupported says so.
    """
    if name.endswith(".json"):
        return body
    if unsupported(name, body):
        raise Unsupported(f"{name} is not plain Markdown, so verify.py does not read it; see the markdown check")
    return fenced_as_text(body)


def incident_mentions(name: str, body: str):
    """Yield (runs, others, strays, task, trial) for each task-and-trial mention in a file.

    runs lists, in order and once each, the runs named as Run N in the same
    sentence or table row as the mention; others lists every other way that
    sentence or row mentions a run, such as "run 1", "Runs 1", or "the second
    run"; strays lists the other numbers the sentence holds, such as the 2 in
    "Run 1 and #2". Only one run, named as Run N, with no other mention of a run
    and no other number, ties the mention to that run. Each is read in the
    words as Markdown shows them (see visible), so formatting inside a mention
    cannot hide it, and a run or number in a link's path is not read.
    """
    for unit in sentences(name, shown_body(name, body)):
        runs: list[str] = []
        others: list[str] = []
        shown = visible(unit)
        for m in RUN.finditer(shown):
            one = ONE_RUN.fullmatch(m.group(0))
            if one:
                runs.append(f"Run {one.group(1)}")
            else:
                others.append(m.group(0))
        for m in INCIDENT.finditer(shown):
            yield (list(dict.fromkeys(runs)), others, stray_numbers(unit),
                   m.group(1) or m.group(4), int(m.group(2) or m.group(3)))


def unread_mentions(name: str, body: str) -> list[tuple[str, int]]:
    """(task, trial) of each mention that the file's text holds but no one sentence, row, or string does.

    Such a mention is split between two blocks, or partly hidden as a list
    marker, heading mark, or table cell border, as in "T-5 trial" with "2. ",
    "## 2", or "| 2 |" starting the next line, or ended by a heading's
    underline or closing marks, as in "T-5 trial" with "===" or "##" after it.
    The text is read with its lines joined and its underlines dropped, once
    without the quote markers that open them, and once without any marker
    that opens them, any heading mark, opening or closing, or any cell border.
    Both readings, and each sentence, are read as Markdown shows them.
    """
    def found(words: str) -> Counter:
        return Counter((m.group(1) or m.group(4), int(m.group(2) or m.group(3))) for m in INCIDENT.finditer(words))

    def opened(line: str, everything: bool) -> str:
        content = line.strip()
        while (mark := CONTAINER.match(content)) and (everything or mark.group(0) == ">"):
            content = content[mark.end():].lstrip()
        if UNDERLINE.fullmatch(content):
            return ""
        if everything:
            if content.startswith("#"):
                content = CLOSING_HASHES.sub("", re.sub(r"^#+\s*", "", content))
            content = content.replace("|", " ")
        return content

    body = shown_body(name, body)
    read = sum((found(visible(unit)) for unit in sentences(name, body)), Counter())
    if name.endswith(".json"):
        readings = [" ".join(blocks(name, body))]
    else:
        readings = [" ".join(opened(line, everything) for line in body.splitlines()) for everything in (False, True)]
    lost = Counter()
    for reading in readings:
        lost |= found(visible(reading)) - read
    return sorted(lost)


def suite_pins() -> tuple[dict[str, str], list[str]]:
    """(version field -> the value compared runs hold fixed, problems), from 3-test-cases.md.

    The suite states them once, in a sentence of its own that holds nothing else:
    Runs that are compared hold these versions fixed: the model, `name`, and
    the graders, `name`. Each field may be named only once, and no other
    sentence may say which versions are held fixed.
    """
    units = sentences("3-test-cases.md", shown_body("3-test-cases.md", text("3-test-cases.md")))
    said = [unit for unit in units if PINS_SAID.search(visible(unit))]
    if not said:
        return {}, ["3-test-cases.md does not name the versions compared runs hold fixed "
                    "(written as: Runs that are compared hold these versions fixed: the model, `name`.)"]
    if sum(len(PINS_SAID.findall(visible(unit))) for unit in units) > 1:
        return {}, ["3-test-cases.md states more than once which versions compared runs hold fixed"]
    # Only a line break inside `code` survives squashing; a name that breaks across lines is not compared.
    if "\n" in said[0]:
        return {}, [f"3-test-cases.md: a version held fixed breaks across lines in {said[0]!r}; "
                    "write each `name` on one line"]
    whole = PINS.fullmatch(said[0])
    if not whole:
        return {}, [f"3-test-cases.md: the versions held fixed must be a sentence of its own, written as "
                    f"Runs that are compared hold these versions fixed: the model, `name`., not {said[0]!r}"]
    stated = whole.group(1)
    one = rf"the (?:{'|'.join(VERSION_FIELDS)}), `[^`\n]+`"
    if not re.fullmatch(rf"{one}(?:(?:, |,? and ){one})*", stated):
        return {}, [f"3-test-cases.md: cannot read the versions held fixed, {stated!r}; write each as "
                    "the model, `name`, joined by commas and 'and', and end the sentence there"]
    pairs = re.findall(rf"the ({'|'.join(VERSION_FIELDS)}), `([^`\n]+)`", stated)
    twice = repeated([field for field, _ in pairs])
    if twice:
        return {}, [f"3-test-cases.md pins the {field} more than once" for field in twice]
    return dict(pairs), []


def top_level_items(markdown: str) -> int:
    """How many numbered list items a section has at the first level of its lists.

    An item opens with a number, a full stop or parenthesis, and a space or
    tab: "1. " or "1) ". The first such item may be indented up to three
    spaces; an item indented as far as the first one's text, or further, is
    nested inside it and not counted. A list ends at a line less indented
    than its first item's text that follows a blank line, or at a fence, and a
    list after it starts its own first level. Every list's first-level items
    count, so a section with two lists counts the items of both. Nothing in a
    fenced code block counts, though everywhere else a fenced block is read
    like any other text.
    """
    count, column, fence, blank = 0, None, None, False
    for line in markdown.expandtabs(4).splitlines():
        stripped = line.lstrip(" ")
        indent = len(line) - len(stripped)
        opener = re.match(r"(`{3,}|~{3,})", stripped) if indent <= 3 else None
        if fence:
            if opener and opener.group(1)[0] == fence[0] and len(opener.group(1)) >= len(fence) \
                    and not stripped[opener.end():].strip():
                fence = None
            continue
        item = re.match(r"\d{1,9}[.)] +(?=\S)", stripped)
        if column is not None and not item and indent < column and (blank or opener):
            column = None
        if opener:
            fence = opener.group(1)
            continue
        blank = not stripped
        if item and (indent < column if column is not None else indent <= 3):
            count += 1
            if column is None:
                column = indent + item.end()
    return count


def lettered(who: str) -> bool:
    """Whether a person or role is written as words of letters, joined by a space, an apostrophe, or a hyphen.

    A letter may be of any alphabet and carry any marks Unicode gives it, such
    as an accent written as a separate character or a vowel sign in Devanagari
    or Arabic. A numeral, such as ² or Ⅱ, is not a letter.
    """
    shape = "".join("a" if unicodedata.category(c).startswith("L") else "m" if unicodedata.category(c).startswith("M")
                    else c for c in who)
    return re.fullmatch(r"(?:am*)+(?:[ '’-](?:am*)+)*", shape) is not None


def approval_decision() -> tuple[str, str, str]:
    """(who, date, stage) of the promotion review's approval.

    Read from the sentence that opens "Decision and evidence" and nowhere else,
    which must be whole: The research lead approved the change on 2026-11-17 at
    stage **Recommend**., or the same ending ", with three conditions:". The
    review may say that the change is approved only there, in any tense. Its
    Human approval section ticks one item: approved, for a sentence that ends at
    the stage, or conditions required, for one that states its conditions, whose
    number must be the number of numbered items at the first level of the lists
    in "Decision and evidence" (see top_level_items).
    """
    review = shown_body(REVIEW, text(REVIEW))
    decision = section(review, "Decision and evidence")
    # Conditions are counted in the section as written, since top_level_items reads fences and skips what they hold.
    numbered = section(text(REVIEW), "Decision and evidence")
    opening = (sentences(REVIEW, decision) or [""])[0]
    match = APPROVAL.fullmatch(opening)
    if not match or not lettered(match.group(1)):
        raise ValueError(f"{REVIEW}: 'Decision and evidence' does not open with who approved the change, when, "
                         "and at which stage, in a sentence of its own (The <person> approved the change on <date> "
                         f"at stage **<stage>**. or ..., with <number> conditions:), not {opening!r}")
    if len(APPROVAL_SAID.findall(visible(" ".join(sentences(REVIEW, review))))) > 1:
        raise ValueError(f"{REVIEW} says more than once that the change is approved")
    ticked = [t.lower() for t in re.findall(r"^\s*- \[[xX]\] (.+?)\s*$", section(review, "Human approval"), re.MULTILINE)]
    if ticked not in (["approved"], ["conditions required"]):
        raise ValueError(f"{REVIEW}: Human approval ticks {', '.join(ticked) or 'nothing'}; the change counts as "
                         "approved only when approved, or conditions required, is the one item ticked")
    stated = match.group(4)
    if stated is None and ticked != ["approved"]:
        raise ValueError(f"{REVIEW}: the approval states no conditions, but Human approval ticks {ticked[0]}")
    if stated is not None:
        listed = top_level_items(numbered)
        if ticked != ["conditions required"]:
            raise ValueError(f"{REVIEW}: the approval states conditions, but Human approval ticks {ticked[0]}")
        if number(stated) == 0:
            raise ValueError(f"{REVIEW}: the approval states {stated} conditions; an approval with conditions "
                             "states at least one, and an approval without them ends at the stage")
        if number(stated) != listed:
            raise ValueError(f"{REVIEW}: the approval states {stated} conditions, but 'Decision and evidence' "
                             f"numbers {listed}")
    return match.group(1), match.group(2), match.group(3).lower().replace(" ", "_")


def version_move() -> tuple[tuple[str, str] | None, list[str]]:
    """((record IDs, version) that the promotion review moves to a new version, or None; problems).

    Read from the ticked compatibility line, which must be exactly:
    - [x] compatibility is preserved or intentionally versioned: DS-BRIEF-001 and ES-BRIEF-001 move to v1.1
    The line ends at the version. The review may state a move to a version only
    there, in any tense; anywhere else, move to v<version> and move to version
    <version> each count as a second statement. A move that cannot be read is
    no move, so no record decides the version it names.
    """
    review = shown_body(REVIEW, text(REVIEW))
    if len(MOVE_SAID.findall(visible(" ".join(sentences(REVIEW, review))))) > 1:
        return None, [f"{REVIEW} states a move to a new version more than once"]
    items = [line.strip() for line in review.splitlines() if COMPATIBILITY_ITEM.match(line.strip())]
    if len(items) > 1:
        return None, [f"{REVIEW} lists the compatibility item more than once"]
    match = COMPATIBILITY.fullmatch(items[0]) if items else None
    if match:
        return (match.group(1), match.group(2)), []
    if items and items[0].startswith(("- [x]", "- [X]")) and MOVE_WORD.search(visible(items[0])):
        return None, [f"{REVIEW}: cannot read the version move on the ticked compatibility line, {items[0]!r}; write it "
                      "as <IDs> move to v<number>, such as v1.1, and end the line there"]
    return None, []


def workflow_hold() -> tuple[str, str, str] | None:
    """(who, stage, date) of the hold the promotion review records, or None.

    Written as a sentence of its own, and whole:
    The research lead held the workflow at Draft on 2026-11-11.
    The review may say that the workflow is held only there, in any tense.
    """
    units = sentences(REVIEW, shown_body(REVIEW, text(REVIEW)))
    said = [unit for unit in units if HOLD_SAID.search(visible(unit))]
    if not said:
        return None
    if sum(len(HOLD_SAID.findall(visible(unit))) for unit in units) > 1:
        holds = "; ".join(f"at {stage} on {date}" for unit in said
                          for stage, date in re.findall(rf"the workflow at ([A-Za-z ]+?) on {DATE}", unit))
        raise ValueError(f"{REVIEW} records more than one hold ({holds or 'not all of them dated'})")
    match = HOLD.fullmatch(said[0])
    if not match or not lettered(match.group(1)):
        raise ValueError(f"{REVIEW}: the hold must be a sentence of its own, written as The <person> held the "
                         f"workflow at <stage> on <date>., not {said[0]!r}")
    return match.group(1), match.group(2), match.group(3)


def stage_authority(change: dict, delegation: dict) -> str | None:
    """None when the record a stage change cites decided that stage on that date; otherwise what is wrong.

    Three kinds of record decide a stage: an approved version of the
    delegation spec whose revision sets it, the promotion review that approves
    it, and a critical review finding, which can only return the workflow to
    Draft or Observe.
    """
    record, stage, date = change.get("record") or "", change.get("stage") or "", change.get("date")
    versioned = VERSIONED_REF.fullmatch(record)
    if versioned and versioned.group(1) == delegation.get("spec_id"):
        revision = next((r for r in delegation.get("revision_history", []) if r["version"] == versioned.group(2)), None)
        if revision is None:
            return f"cites {record}, a version that does not exist"
        if revision["date"] != date:
            return f"cites {record}, which is dated {revision['date']}"
        if stage not in revision["change"] and stage.replace("_", " ") not in revision["change"].lower():
            return f"cites {record}, which does not set the stage {stage}"
        return None
    review = text(REVIEW)
    review_id = re.match(r"# Promotion Review: (\S+)", review)
    if review_id and record == review_id.group(1):
        try:
            _, approved, decided = approval_decision()
        except ValueError as error:
            return f"cites {record}, but {error}"
        if decided != stage:
            return f"cites {record}, which decides another stage"
        if approved != date:
            return f"cites {record}, which was approved on another date"
        return None
    packet = text("4-review-packet-001.md")
    packet_id = re.match(r"# Review Packet: (\S+)", packet)
    finding = re.fullmatch(r"(\S+), finding (F-\d+)", record)
    if finding and packet_id and finding.group(1) == packet_id.group(1):
        row = {r[0]: r for r in table(section(packet, "Findings"))}.get(finding.group(2))
        if row is None or row[1].lower() != "critical":
            return f"cites {record}, which is not a critical finding"
        if stage not in ROLLBACK_STAGES:
            return f"cites {record}; a critical finding can only return the workflow to Draft or Observe"
        dated = re.search(DATE, section(packet, "Task ID and lane"))
        if not dated or dated.group(1) != date:
            return f"cites {record}, which is dated otherwise"
        # The finding is the reason; the owner's decision of where to hold the workflow is recorded separately.
        try:
            held = workflow_hold()
        except ValueError as error:
            return f"cites {record}, but {error}"
        if not held:
            return f"cites {record}, but {REVIEW} does not record who held the workflow, where, and when"
        who, held_stage, held_date = held
        if not same(who, delegation["owner"]):
            return (f"cites {record}, but {REVIEW} records that {named(who)} held the workflow; "
                    f"the stage is the owner's, {named(delegation['owner'])}, to change")
        if (held_stage.lower().replace(" ", "_"), held_date) != (stage, date):
            return f"cites {record}, but {REVIEW} records that the workflow was held at {held_stage} on {held_date}"
        return None
    return f"cites {record!r}, which is not a record that decides a stage"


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


def suite_rows() -> dict[str, list[str]]:
    """Test -> its row in 3-test-cases.md: Test, Name, Type, Severity, Criterion, Requirement, Grader."""
    return {row[0]: row for row in table(section(text("3-test-cases.md"), "Tests"))}


def expected_moments() -> dict[str, str | None]:
    """Item -> the UTC moment or range its decision rests on, worked out by hand in 3-test-cases.md."""
    rows = table(section(text("3-test-cases.md"), "Expected results"))
    return {row[0]: (None if row[4] == "none" else row[4]) for row in rows}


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


def date_in(body: str, pattern: str, where: str) -> str:
    match = re.search(pattern, body)
    if not match:
        raise ValueError(f"{where} gives no date matching {pattern!r}")
    return match.group(1)


def number(word: str) -> int:
    if word.isdigit():
        return int(word)
    if word.lower() not in NUMBERS:
        raise ValueError(f"cannot read the number {word!r}")
    return NUMBERS[word.lower()]


def stated_counts(name: str) -> dict[str, int]:
    """The decision counts a completion packet states, as in 'On the twelve fixture items: six include, six exclude.'"""
    match = re.search(r"On the (\w+) fixture items: (\w+) include, (\w+) exclude(?:, (\w+) escalate)?", text(name))
    if not match:
        raise ValueError(f"{name} does not state its decision counts")
    total, include, exclude, escalate = match.groups()
    return {"items": number(total), "include": number(include), "exclude": number(exclude),
            "escalate": number(escalate) if escalate else 0}


def counts_of(decisions: dict[str, str]) -> dict[str, int]:
    counts = Counter(decisions.values())
    return {"items": len(decisions), "include": counts["include"], "exclude": counts["exclude"],
            "escalate": counts["escalate"]}


def checker_decisions() -> list[dict]:
    return load_checker().run(HERE / "evidence/candidates.json")["decisions"]


def run_decisions(run: dict) -> dict[str, str]:
    """The decisions a trial run used: the current checker's, or a recorded decisions file."""
    source = run.get("decisions_from", "")
    if source == "check_items.py":
        return {d["id"]: d["decision"] for d in checker_decisions()}
    if source.endswith(".json"):
        return load(source)["decisions"]
    raise ValueError(f"{run['run']}: decisions_from must be check_items.py or a decisions file")


def record_ids() -> set[str]:
    """Every record ID defined here: the JSON records, and the Markdown records named in their titles."""
    found = set(records())
    for path in sorted(HERE.glob("*.md")):
        title = re.match(r"# [^:\n]+: ([A-Z]{2}-[A-Z]+-\d{3})\s*$", text(path.name), re.MULTILINE)
        if title:
            found.add(title.group(1))
    return found


def same(one: str, other: str) -> bool:
    """Whether two records name the same person or role: compared in one Unicode form, in any case and spacing."""
    return all(isinstance(x, str) for x in (one, other)) and \
        " ".join(unicodedata.normalize("NFC", one).casefold().split()) == \
        " ".join(unicodedata.normalize("NFC", other).casefold().split())


def named(who: str) -> str:
    """A person or role as a message gives it, in quotation marks: as the record holds it, or, from Markdown, as read.

    A name read from a sentence in Markdown is read as Markdown shows it, with
    each run of spaces and line breaks as one space; a name from JSON is as
    written.
    """
    return f'"{who}"'


def required_approvals() -> dict[str, tuple[str, str | None, str | None, str | None]]:
    """Approval ID -> (who must give it, on what date, in which record, why no record does), as the records call for.

    Each approved spec's current version is approved by its owner, in the
    record that decided that version: the spec itself, on the date of its
    revision to that version, or else the promotion review that moves it to
    that version, on the date of that review's approval, when its owner is the
    one who signed that review. The promotion review is approved by whoever it
    says approved the change, on that date. Date and record are None when no
    record holds the owner's approval of the version, and the last item says why.
    """
    ident = re.match(r"# Promotion Review: (\S+)", text(REVIEW))
    if not ident:
        raise ValueError(f"{REVIEW} does not give its record ID in its title")
    who, approved, _ = approval_decision()
    moved, _ = version_move()
    required: dict[str, tuple[str, str | None, str | None, str | None]] = {}
    for path in sorted(HERE.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("spec_id") and data.get("status") == "approved":
            revision = next((r for r in data.get("revision_history") or [] if r["version"] == data["version"]), None)
            if revision:
                decided = (revision["date"], path.name, None)
            elif moved and moved[1] == data["version"] and mentions(moved[0], data["spec_id"]):
                if same(who, data["owner"]):
                    decided = (approved, REVIEW, None)
                else:
                    decided = (None, None, f"{REVIEW} moves it to v{data['version']}, but {named(who)} signed "
                                           f"that review, not its owner")
            else:
                decided = (None, None, "no record decides this version")
            required[f"{data['spec_id']} v{data['version']}"] = (data["owner"], *decided)
    required[ident.group(1)] = (who, approved, REVIEW, None)
    return required


def records() -> dict[str, set[str]]:
    """Record ID -> its known versions, from the JSON records in this folder."""
    found: dict[str, set[str]] = {}
    for path in sorted(HERE.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        ident = data.get("spec_id") or data.get("task_id")
        if ident:
            versions = {data["version"]} if "version" in data else set()
            versions |= {h["version"] for h in data.get("revision_history", [])}
            found[ident] = versions
    return found


APPROVAL_FIELDS = {"given_by": "approver", "file": "file", "date": "date", "covers": "list of the rules it covers"}


def trace_approvals(trace: dict) -> tuple[list[dict], list[str]]:
    """(the approvals in trace.json that have an ID, what is wrong with the rest of the list)."""
    listed = trace.get("approvals")
    if not isinstance(listed, list):
        return [], ["trace.json has no list of approvals"]
    found, problems = [], []
    for number, approval in enumerate(listed, 1):
        if isinstance(approval, dict) and isinstance(approval.get("id"), str):
            found.append(approval)
        else:
            missing = unreadable(approval) if isinstance(approval, dict) else []
            problems.append(f"approval {number} in trace.json has no ID"
                            + (f", and does not give its {fields(missing)}" if missing else ""))
    return found, problems


def unreadable(approval: dict) -> list[str]:
    """The fields of an approval in trace.json that are missing or not what they should be."""
    missing = [field for field in ("given_by", "file", "date") if not isinstance(approval.get(field), str)]
    covers = approval.get("covers")
    if not isinstance(covers, list) or not all(isinstance(rule, str) for rule in covers):
        missing.append("covers")
    return missing


def fields(missing: list[str]) -> str:
    """The names of unreadable approval fields, as a phrase: approver, file, and date."""
    names = [APPROVAL_FIELDS[field] for field in missing]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + (", " if len(names) > 2 else " ") + "or " + names[-1]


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
    spec = importlib.util.spec_from_file_location("template_check", foundation / TEMPLATE_CHECK)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    problems = []
    for name, template in PACKETS.items():
        try:
            # The same check as: template_check.py <file> --complete [--template <template>]
            result = tool.check(HERE / name, foundation / template if template else None,
                                tool.DEFAULT_TEMPLATE_DIR, complete=True)
        except (OSError, LookupError, UnicodeDecodeError) as error:
            problems.append(f"{name}: {tool.redact(str(error))}")
            continue
        if result["ok"]:
            continue
        found = [f"{name}: {key.replace('_', ' ')}: {part}" for key, value in result.items()
                 if isinstance(value, list) and key != "possible_secrets" for part in value]
        if result["possible_secrets"]:
            found.append(f"{name}: possible secret; value not shown")
        problems += found or [f"{name}: fails template_check.py --complete"]
    return problems, f"{len(PACKETS)} documents pass template_check.py --complete"


def check_checker(_: Path):
    listed = [item["id"] for item in load("evidence/candidates.json")["items"]]
    repeated = sorted({i for i in listed if listed.count(i) > 1})
    if repeated:
        return [f"evidence/candidates.json lists {', '.join(repeated)} more than once"], ""
    items = {item["id"]: item for item in load("evidence/candidates.json")["items"]}
    expected = expected_results()
    moments = expected_moments()
    suite = suite_rows()
    output = {d["id"]: d for d in checker_decisions()}
    problems = []
    for item in items:
        if item not in expected:
            problems.append(f"{item} is not covered by any test in 3-test-cases.md")
    for item, (test, decision) in expected.items():
        record = output.get(item)
        if record is None:
            problems.append(f"3-test-cases.md expects {item}, which is not in the candidate list")
            continue
        if record["decision"] != decision:
            problems.append(f"{item} ({test}): expected {decision}, check_items.py says {record['decision']}")
        rule = suite[test][5] if test in suite else None
        if record["rule"] != rule:
            problems.append(f"{item}: check_items.py names {record['rule']}, but {test} tests {rule}")
        if record["utc"] != moments.get(item):
            problems.append(f"{item}: check_items.py used {record['utc']}; 3-test-cases.md works out {moments.get(item)}")
        if not record["reason"] or (record["utc"] and record["utc"] not in record["reason"]):
            problems.append(f"{item}: check_items.py's reason does not show the moment or range it used")
    # A test written out in full must expect what the suite expects.
    for card in sorted(HERE.glob("3-test-case-T-*.md")):
        test = re.search(r"T-\d+", card.stem).group(0)
        body = section(text(card.name), "Authoritative expected result")
        stated = dict(re.findall(r"^- (I-\d+): (include|exclude|escalate)\b", body, re.MULTILINE))
        wanted = {i: d for i, (t, d) in expected.items() if t == test}
        if stated != wanted:
            problems.append(f"{card.name} expects {stated}; 3-test-cases.md expects {wanted}")
    decided = {i: d["decision"] for i, d in output.items()}
    if stated_counts("4-completion-packet-002.md") != counts_of(decided):
        problems.append(f"4-completion-packet-002.md states counts that differ from check_items.py: {counts_of(decided)}")
    return problems, (f"check_items.py decides all {len(output)} items as 3-test-cases.md expects, "
                      f"each with its rule and UTC moment")


def rule_fields(req: dict) -> list[str]:
    """What is missing, blank, or of the wrong kind among a requirement's own fields.

    The full check and --changed read these the same way, so a record the
    query cannot use never passes the full check.
    """
    rid = req["id"]
    problems = []
    if not isinstance(req.get("summary"), str) or not req["summary"].strip():
        problems.append(f"{rid} has no summary")
    if not isinstance(req.get("checker"), bool):
        problems.append(f"{rid} does not say whether check_items.py applies it: its checker field must be true or false")
    acceptance = req.get("acceptance")
    if not isinstance(acceptance, list) or not acceptance or not all(isinstance(ac, str) for ac in acceptance):
        problems.append(f"{rid} does not give its acceptance criteria as a list of IDs")
    else:
        problems += [f"{rid} lists acceptance criterion {ac} more than once" for ac in repeated(acceptance)]
    files = req.get("must_appear_in")
    if not isinstance(files, list) or not all(isinstance(name, str) for name in files):
        problems.append(f"{rid} does not give the files it must appear in as a list of file names")
    elif not files:
        problems.append(f"{rid} names no file it must appear in")
    else:
        problems += [f"{rid}: {problem}" for problem in map(not_a_file, files) if problem]
        problems += [f"{rid} lists {name} more than once in the files it must appear in" for name in repeated(files)]
    origin = req.get("origin")
    if not isinstance(origin, str):
        problems.append(f"{rid} does not give its origin as a file and section")
    elif problem := not_a_file(origin.partition(", ")[0]):
        problems.append(f"{rid}: its origin, {problem}")
    else:
        problems += origin_sections(rid, origin)
    return problems


def origin_sections(rid: str, origin: str) -> list[str]:
    """What is wrong with the sections an origin names: "file, section", or "file, section and section".

    Each section is named by words of one heading in that file, whole, in any
    case, so "Section 1" is not "Section 10", "rack" is not "Backtracking", and
    a name that fits two headings, such as "Section", names neither. A heading
    inside a fenced code block is not one.
    """
    name, _, anchors = origin.partition(", ")
    if not anchors.strip():
        return [f"{rid}: its origin, {origin!r}, names no section of {name}"]
    parts = [anchor.strip() for anchor in anchors.split(" and ")]
    if not all(parts):
        return [f"{rid}: its origin, {origin!r}, names a blank section"]
    problems = [f"{rid}: its origin names the section {anchor!r} more than once" for anchor in repeated(parts)]
    headings = re.findall(r"^#+[ \t]+(.+?)[ \t]*$", fenced_as_text(text(name)), re.MULTILINE)
    for anchor in dict.fromkeys(parts):
        fits = [h for h in headings if re.search(rf"(?<![\w.-]){re.escape(anchor.lower())}(?![\w.-]*\w)", h.lower())]
        if not fits:
            problems.append(f"{rid}: its origin, {name}, has no section '{anchor}'")
        elif len(fits) > 1:
            problems.append(f"{rid}: its origin's section '{anchor}' fits more than one heading in {name}: "
                            f"{', '.join(repr(h) for h in fits)}")
    return problems


def not_a_file(name: str) -> str | None:
    """What is wrong with a file name a record gives, or None when it names a file in this folder.

    The name must be the file's path from this folder, spelled as on disk with
    forward slashes, such as README.md or evidence/trials.json, so that each
    file has one name: ./README.md, evidence/../README.md, an absolute path,
    or readme.md where the file system ignores case each name README.md
    another way, and are refused.
    """
    path = HERE / name
    if not path.resolve().is_relative_to(HERE):
        return f"{name} is outside the worked example's folder"
    if not path.exists():
        return f"{name} does not exist"
    if not path.is_file():
        return f"{name} is not a file"
    written = path.resolve().relative_to(HERE).as_posix()
    if written != name:
        return f"{name} names {written} another way; write it as {written}"
    return None


def criterion_fields(ac: dict) -> list[str]:
    """What is missing or of the wrong kind in an acceptance criterion's tests."""
    tests = ac.get("tests")
    if not isinstance(tests, list) or not tests or not all(isinstance(test, str) for test in tests):
        return [f"{ac['id']} does not give its tests as a list of test IDs"]
    return [f"{ac['id']} lists test {test} more than once" for test in repeated(tests)]


def identified(entries, kind: str, problems: list[str]) -> list[dict]:
    """The entries of a trace.json list that are objects with an ID; each other one is a problem."""
    found = []
    for index, entry in enumerate(entries, 1):
        if isinstance(entry, dict) and isinstance(entry.get("id"), str):
            found.append(entry)
        else:
            problems.append(f"{kind} {index} in trace.json has no ID")
    return found


def check_trace(_: Path):
    trace = load("trace.json")
    suite = suite_rows()
    expected = expected_results()
    execution = text("3-execution-spec.json")
    approvals, problems = trace_approvals(trace)
    requirements = identified(trace["requirements"], "requirement", problems)
    defined = identified(trace["acceptance"], "acceptance criterion", problems)
    # A requirement or criterion whose own fields cannot be read is named, and its links are not followed.
    rules = []
    for req in requirements:
        shape = rule_fields(req)
        problems += shape
        if not shape:
            rules.append(req)
    criteria: dict[str, list[str]] = {}
    for ac in defined:
        shape = criterion_fields(ac)
        problems += shape
        criteria.setdefault(ac["id"], [] if shape else ac["tests"])
    owner = {ac: req["id"] for req in requirements if isinstance(req.get("acceptance"), list)
             for ac in req["acceptance"] if isinstance(ac, str)}
    for kind, values in (("requirement", [r["id"] for r in requirements]),
                         ("acceptance criterion", [a["id"] for a in defined]),
                         ("approval", [a["id"] for a in approvals])):
        for ident in repeated(values):
            problems.append(f"trace.json lists {kind} {ident} more than once")
    for test in repeated([row[0] for row in table(section(text("3-test-cases.md"), "Tests"))]):
        problems.append(f"3-test-cases.md lists test {test} more than once")
    for req in rules:
        for ac in req["acceptance"]:
            if ac not in criteria:
                problems.append(f"{req['id']} names {ac}, which trace.json does not define")
        for name in req["must_appear_in"]:
            if not mentions(text(name), req["id"]):
                problems.append(f"{req['id']} does not appear in {name}")
    rule_ids = {req["id"] for req in requirements}
    problems += version_move()[1]
    try:
        required = required_approvals()
    except ValueError as error:
        return problems + [str(error)], ""
    # Every entry's fields are read, whether or not a record calls for it and however often it is listed.
    entries: dict[str, list[dict]] = {}
    for approval in approvals:
        entries.setdefault(approval["id"], []).append(approval)
        missing = unreadable(approval)
        if missing:
            problems.append(f"approval {approval['id']}: trace.json does not give its {fields(missing)}")
    for ident, (who, date, record, why) in required.items():
        if ident not in entries:
            problems.append(f"the records call for approval {ident} by {named(who)}, but trace.json does not list it")
            continue
        if record is None:
            problems.append(f"approval {ident}: {why}, so nothing records the approval of {named(who)}")
        for approval in entries[ident]:
            missing = unreadable(approval)
            if "given_by" not in missing and not same(approval["given_by"], who):
                problems.append(f"approval {ident}: trace.json says {named(approval['given_by'])}; the record says {named(who)}")
            if record is not None and "file" not in missing and approval["file"] != record:
                problems.append(f"approval {ident}: trace.json cites {approval['file']}; the record that decided it is {record}")
            if record is not None and "date" not in missing and approval["date"] != date:
                problems.append(f"approval {ident}: trace.json dates it {approval['date']}; {record} decided it on {date}")
            if "covers" not in missing and set(approval["covers"]) != rule_ids:
                problems.append(f"approval {ident} covers {approval['covers']}, not every rule in trace.json")
    # An approval no record calls for, including one for a version that does not exist, fails here.
    for ident in sorted(set(entries) - set(required)):
        problems.append(f"trace.json lists approval {ident}, which no record calls for")
    problems = list(dict.fromkeys(problems))
    for ac, tests in criteria.items():
        if ac not in owner:
            problems.append(f"{ac} belongs to no requirement")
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
        if req_id not in rule_ids:
            problems.append(f"README.md trace table lists {req_id}, which trace.json does not")
            continue
        req = next((r for r in rules if r["id"] == req_id), None)
        if req is None:
            continue
        tests = [t for ac in req["acceptance"] for t in criteria.get(ac, [])]
        items = sorted(i for i, (t, _) in expected.items() if t in tests)
        if ids(row[1], "AC") != req["acceptance"]:
            problems.append(f"README.md trace table: {req_id} criteria differ from trace.json")
        if ids(row[2], "T") != tests:
            problems.append(f"README.md trace table: {req_id} tests differ from trace.json")
        if sorted(ids(row[3], "I")) != items:
            problems.append(f"README.md trace table: {req_id} items differ from 3-test-cases.md")
    for req in requirements:
        if req["id"] not in seen:
            problems.append(f"README.md trace table is missing {req['id']}")
    count = len(requirements)
    return problems, (f"{count} requirements trace to {len(criteria)} criteria, {len(suite)} tests, "
                      f"their origins, and {len(approvals)} approvals")


def check_quotes(_: Path):
    rules = {d["id"]: " ".join(d["rule"].split()) for d in load("1-delegation-spec.json")["decisions"]}
    # Only true or false says whether the checker applies a rule; the trace check names the entries that say neither.
    requirements = identified(load("trace.json")["requirements"], "requirement", [])
    applied = [r["id"] for r in requirements if r.get("checker") is True]
    facts = load(CURRENT_ORDER)["known_facts"]
    doc = load_checker().__doc__ or ""
    problems = [f"{r['id']}: its checker field must be true or false, so it is not known whether "
                f"check_items.py quotes it" for r in requirements if not isinstance(r.get("checker"), bool)]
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


def order_001_date() -> str:
    """The date TC-BRIEF-001's objective compares with: '... is 2026-11-01 or later'."""
    return date_in(load("4-task-contract-001.json")["objective"], rf"{DATE} or later", "4-task-contract-001.json")


def order_001_rule(item: dict, cutoff_date: str) -> str:
    """TC-BRIEF-001's rule as written: the calendar date on the primary source, cutoff_date or later.

    The order offered no escalate outcome. For an item with no primary source,
    the implementer's recorded assumption was to exclude it.
    """
    primary = [s for s in item["sources"] if s["kind"] == "primary"]
    if not primary:
        return "exclude"
    source = primary[0]
    dates = [source["published"][:10]]
    dates += [u["at"][:10] for u in source.get("updates", []) if u["kind"] == "material"]
    return "include" if max(dates) >= cutoff_date else "exclude"


def check_review(_: Path):
    items = load("evidence/candidates.json")["items"]
    run1 = load("evidence/run1_decisions.json")["decisions"]
    expected = expected_results()
    cutoff_date = order_001_date()
    problems = []
    for item in items:
        if run1.get(item["id"]) != order_001_rule(item, cutoff_date):
            problems.append(f"Run 1 decided {item['id']} differently from TC-BRIEF-001's rule as written")
    if stated_counts("4-completion-packet-001.md") != counts_of(run1):
        problems.append(f"4-completion-packet-001.md states counts that differ from Run 1: {counts_of(run1)}")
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
    suite = suite_rows()
    expected = expected_results()
    evidence = {row[0]: row for row in table(section(text("4-promotion-review.md"), "Decision and evidence"))}
    problems = []
    for name in repeated([run["run"] for run in trials["runs"]]):
        problems.append(f"trials.json records {name} more than once")
    for run in trials["runs"]:
        for task, trial in repeated([(v["task"], v["trial"]) for v in run["critical_violations"]]):
            problems.append(f"{run['run']}: the violation in {task}, trial {trial} is recorded more than once")
    # Which versions stay fixed is the suite's rule, not the evidence file's to choose.
    pins, pin_problems = suite_pins()
    problems += pin_problems
    if not pin_problems and sorted(trials.get("pinned", [])) != sorted(pins):
        problems.append(f"trials.json pins {trials.get('pinned', [])}; 3-test-cases.md holds {sorted(pins)} fixed")
    for field, value in pins.items():
        for run in trials["runs"]:
            recorded_value = str(run.get("versions", {}).get(field))
            if recorded_value != value:
                problems.append(f"3-test-cases.md holds the {field} at {value}, but {run['run']} records {recorded_value}")
    recorded = {(run["run"], v["task"], v["trial"]) for run in trials["runs"] for v in run["critical_violations"]}
    for path in sorted(HERE.rglob("*")):
        if path.is_file() and path.suffix in {".md", ".json"}:
            name, body = path.relative_to(HERE).as_posix(), path.read_text(encoding="utf-8")
            try:
                shown_body(name, body)
            except Unsupported as error:
                problems.append(str(error))
                continue
            for task, trial in unread_mentions(name, body):
                problems.append(f"{name} splits {task}, trial {trial} between two paragraphs, list items, quotes, "
                                f"headings, table cells, or strings, or starts a line of it with a list marker; "
                                f"write it whole, in one sentence")
            for runs, others, strays, task, trial in incident_mentions(name, body):
                if others:
                    problems.append(f"{name} names {task}, trial {trial} in a sentence that mentions a run as "
                                    f"{', '.join(repr(o) for o in others)}; name the run it happened in as Run N, "
                                    f"and no other run")
                elif strays:
                    problems.append(f"{name} names {task}, trial {trial} in a sentence that holds another number, "
                                    f"{', '.join(repr(s) for s in strays)}, which could name another run; give that "
                                    f"number a sentence of its own, since one that names a task and trial may hold "
                                    f"no number but its run, written Run N, the task and trial, dates, IDs such as "
                                    f"R-4, and versions such as v1.1")
                elif not runs:
                    problems.append(f"{name} names {task}, trial {trial} without saying which run")
                elif len(runs) > 1:
                    problems.append(f"{name} names {task}, trial {trial} in a sentence that names "
                                    f"{' and '.join(runs)}; name only the run it happened in")
                elif (runs[0], task, trial) not in recorded:
                    problems.append(f"{name} names {task}, trial {trial} in {runs[0]}, which is not a violation "
                                    f"recorded for {runs[0]}")
    for run in trials["runs"]:
        name, k, results = run["run"], run["k"], run["results"]
        versions = run.get("versions") or {}
        for field in VERSION_FIELDS:
            if not re.search(r"\d", str(versions.get(field, ""))):
                problems.append(f"{name}: versions must name the {field} with its version")
        if sorted(results) != sorted(suite):
            problems.append(f"{name}: results cover {sorted(results)}, the suite is {sorted(suite)}")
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
        if run.get("transcripts_read") != attempted:
            problems.append(f"{name}: {run.get('transcripts_read')} transcripts read for {attempted} trials")
        # The checker is deterministic: a decision-graded test passes every trial or none.
        decisions = run_decisions(run)
        for test, row in suite.items():
            if not row[6].startswith("decisions file"):
                continue
            tested = [i for i, (t, _) in expected.items() if t == test]
            right = all(decisions.get(i) == expected[i][1] for i in tested)
            if results.get(test) != ["pass" if right else "fail"] * k:
                state = "right" if right else "wrong"
                problems.append(f"{name}: {test} records {results.get(test)}, but the run's decisions are "
                                f"{state} for {', '.join(tested)}")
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
        listed = "; ".join(f"{v['task']}, trial {v['trial']}" for v in run["critical_violations"]) or "none"
        if " ".join(row[5].split()).lower() != listed.lower():
            problems.append(f"4-promotion-review.md: {name} critical violations show {row[5]!r}, trials.json says {listed!r}")
    return problems, (f"{len(trials['runs'])} runs: counts, outcomes, transcript counts, versions, and "
                      f"incident mentions match the decisions and the promotion review")


def check_safety(_: Path):
    trials = load("evidence/trials.json")
    delegation = load("1-delegation-spec.json")
    execution = load("3-execution-spec.json")
    history = delegation.get("stage_history", [])
    problems = []
    try:
        decided = approval_decision()[2]
    except ValueError as error:
        problems.append(str(error))
        decided = "(none)"
    if not history:
        problems.append("1-delegation-spec.json has no stage_history")
    for change in history:
        where = f"1-delegation-spec.json stage_history {change.get('date')}"
        if not same(change.get("by"), delegation["owner"]):
            problems.append(f"{where} names {named(change.get('by'))}; the stage is the owner's, {named(delegation['owner'])}, to change")
        authority = stage_authority(change, delegation)
        if authority:
            problems.append(f"{where} {authority}")
        if not (change.get("reason") or "").strip():
            problems.append(f"{where} gives no reason")
    stages = {
        "1-delegation-spec.json deployment_stage": delegation["deployment_stage"],
        "1-delegation-spec.json stage_history, latest": history[-1]["stage"] if history else "(none)",
        "3-execution-spec.json deployment.stage": execution["deployment"].get("stage", ""),
        "4-promotion-review.md decision": decided,
    }
    if len(set(stages.values())) > 1:
        problems.append("the stage differs: " + "; ".join(f"{where} is {value}" for where, value in stages.items()))
    violations = [v for run in trials["runs"] for v in run["critical_violations"]]
    latest = trials["runs"][-1]
    rollback = None
    if violations:
        for where, value in stages.items():
            if value not in LOW_STAGES | {"(none)"}:
                problems.append(f"{where} is {value}; a critical violation holds it at recommend or below")
        first = min(run["date"] for run in trials["runs"] if run["critical_violations"])
        rollback = next((h for h in history if h["stage"] in ROLLBACK_STAGES and h["date"] >= first), None)
        if rollback is None:
            problems.append(f"the critical violation of {first} returns the workflow to Draft or Observe, "
                            "but stage_history records no return")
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
    returned = (f"return to {rollback['stage'].replace('_', ' ').capitalize()} on {rollback['date']} recorded, "
                if rollback else "")
    summary = (f"{len(violations)} critical violation(s) on record; {returned}stage held at "
               f"{stages['1-delegation-spec.json deployment_stage']} everywhere, sending prohibited, "
               f"and {latest['run']} is clean")
    return problems, summary


def check_history(_: Path):
    known = records()
    defined = record_ids()
    problems = []
    references = 0
    for path in sorted(HERE.rglob("*")):
        if not path.is_file() or path.suffix not in {".md", ".json", ".py"} or path.name == "verify.py":
            continue
        name = path.relative_to(HERE).as_posix()
        body = path.read_text(encoding="utf-8")
        for ident in sorted(set(RECORD_ID.findall(body)) - defined):
            problems.append(f"{name} names {ident}, which is not a record here")
        for ident, version in VERSIONED_REF.findall(body):
            references += 1
            if ident not in known:
                problems.append(f"{name} names {ident} v{version}, but no record here is {ident}")
            elif version not in known[ident]:
                problems.append(f"{name} names {ident} v{version}; its versions are {', '.join(sorted(known[ident]))}")
    delegation = load("1-delegation-spec.json")
    revisions = delegation.get("revision_history", [])
    if not revisions or revisions[-1]["version"] != delegation["version"]:
        problems.append("1-delegation-spec.json: the last revision_history entry is not the current version")
        return problems, ""
    candidates = load("evidence/candidates.json")
    runs = load("evidence/trials.json")["runs"]
    order = [
        ("the interview", date_in(text("1-interview.md"), rf"interviewed the research lead on {DATE}", "1-interview.md")),
        (f"DS-BRIEF-001 v{revisions[0]['version']}", revisions[0]["date"]),
        ("the cutoff", candidates["cutoff"][:10]),
        ("the candidate list's collection", candidates["collected_at"][:10]),
        ("TC-BRIEF-001's completion packet",
         date_in(text("4-completion-packet-001.md"), rf"Returned {DATE}", "4-completion-packet-001.md")),
        ("RP-BRIEF-001",
         date_in(section(text("4-review-packet-001.md"), "Task ID and lane"), DATE, "4-review-packet-001.md")),
        (runs[0]["run"], runs[0]["date"]),
        ("the research lead's confirmation in TC-BRIEF-002",
         date_in(" ".join(load(CURRENT_ORDER)["known_facts"]), rf"confirmed R-1 and R-2 as written on {DATE}", CURRENT_ORDER)),
        ("TC-BRIEF-002's completion packet",
         date_in(text("4-completion-packet-002.md"), rf"Returned {DATE}", "4-completion-packet-002.md")),
        (runs[-1]["run"], runs[-1]["date"]),
        ("PR-BRIEF-001's approval", approval_decision()[1]),
        (f"DS-BRIEF-001 v{revisions[-1]['version']}", revisions[-1]["date"]),
    ]
    for (before, first), (after, second) in zip(order, order[1:]):
        if second < first:
            problems.append(f"{after} ({second}) is dated before {before} ({first})")
    stages = [h["date"] for h in delegation.get("stage_history", [])]
    if stages != sorted(stages):
        problems.append("1-delegation-spec.json: stage_history is not in date order")
    if stages and stages[0] != revisions[0]["date"]:
        problems.append("1-delegation-spec.json: stage_history does not start with the first approved version")
    if stages and stages[-1] != revisions[-1]["date"]:
        problems.append("1-delegation-spec.json: the latest stage change and the current version have different dates")
    return problems, (f"{references} versioned references resolve; {len(order)} dated records run in order "
                      f"from {order[0][1]} to {order[-1][1]}")


def check_markdown(_: Path):
    files = sorted(HERE.rglob("*.md"))
    problems = [problem for path in files
                for problem in unsupported(path.relative_to(HERE).as_posix(), path.read_text(encoding="utf-8"))]
    return problems, f"{len(files)} Markdown files are plain Markdown, which verify.py reads as GitHub shows it"


CHECKS = [
    ("markdown", check_markdown),
    ("schemas", check_schemas),
    ("packets", check_packets),
    ("checker", check_checker),
    ("trace", check_trace),
    ("quotes", check_quotes),
    ("review", check_review),
    ("trials", check_trials),
    ("safety", check_safety),
    ("history", check_history),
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
        except (OSError, KeyError, IndexError, ValueError, TypeError, AttributeError) as error:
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


def approvals_to_give_again(rule_id: str, trace: dict) -> list[str]:
    """One line per approval the records call for, with what trace.json gets wrong about it.

    Every approval covers every rule, so a change to any rule reopens all of
    them. The list comes from the records, not from trace.json, so an approval
    that trace.json drops, stops covering the rule with, or leaves a field out
    of, is still listed. The record, approver, and date printed are the
    deciding record's.
    """
    try:
        required = required_approvals()
    except ValueError as error:
        return [f"cannot be worked out: {error} (run verify.py)"]
    approvals, unlisted = trace_approvals(trace)
    entries: dict[str, list[dict]] = {}
    for approval in approvals:
        entries.setdefault(approval["id"], []).append(approval)
    lines = []
    for ident, (who, date, record, why) in required.items():
        if record is None:
            line = f"{ident}, to be given by its owner, {named(who)}; {why}"
        else:
            line = f"{ident} ({record}), given by {named(who)} on {date}"
        listed = entries.get(ident, [])
        notes = ["missing from trace.json"] if not listed else []
        if len(listed) > 1:
            notes.append(f"trace.json lists it {len(listed)} times")
        for approval in listed:
            missing = unreadable(approval)
            notes += [f"trace.json does not give its {APPROVAL_FIELDS[field]}" for field in missing]
            if "covers" not in missing and rule_id not in approval["covers"]:
                notes.append(f"trace.json does not have it cover {rule_id}")
            if "given_by" not in missing and not same(approval["given_by"], who):
                notes.append(f"trace.json says it is given by {named(approval['given_by'])}")
            if record is not None and "file" not in missing and approval["file"] != record:
                notes.append(f"trace.json cites {approval['file']}")
            if record is not None and "date" not in missing and approval["date"] != date:
                notes.append(f"trace.json dates it {approval['date']}")
        if record is None:
            notes.append("nothing dates it")
        lines.append(line + (f" ({'; '.join(dict.fromkeys(notes))}; run verify.py)" if notes else ""))
    for ident in sorted(set(entries) - set(required)):
        notes = [f"trace.json does not give its {fields(unreadable(approval))}"
                 for approval in entries[ident] if unreadable(approval)]
        lines.append(f"{ident}: trace.json lists it, but no record calls for it"
                     + "".join(f"; {note}" for note in dict.fromkeys(notes)) + " (run verify.py)")
    for problem in unlisted:
        lines.append(f"{problem} (run verify.py)")
    return lines


def query_problems(req: dict, trace: dict) -> list[str]:
    """What stops --changed from listing a rule's work.

    A field it needs that is missing, blank, or of the wrong kind; an origin
    that does not name its sections (see origin_sections); a criterion,
    test, or file it names, its origin's file included, that does not exist,
    or a file name that is a folder, is outside the worked example's folder,
    or names a file another way than its path (see not_a_file); a criterion
    or file the rule lists twice; or a rule, criterion, or test that
    trace.json or the suite defines more than once, since the query cannot
    tell which definition holds.
    """
    rid = req["id"]
    problems = rule_fields(req)
    named = [r for r in trace["requirements"] if isinstance(r, dict) and r.get("id") == rid]
    if len(named) > 1:
        problems.append(f"trace.json lists requirement {rid} more than once")
    acceptance = req.get("acceptance")
    if not isinstance(acceptance, list) or not all(isinstance(ac, str) for ac in acceptance):
        acceptance = []
    defined = trace.get("acceptance") if isinstance(trace.get("acceptance"), list) else []
    suite = suite_rows()
    listed = [row[0] for row in table(section(text("3-test-cases.md"), "Tests"))]
    for ac in acceptance:
        found = [c for c in defined if isinstance(c, dict) and c.get("id") == ac]
        if not found:
            problems.append(f"{rid} names {ac}, which trace.json does not define")
        elif len(found) > 1:
            problems.append(f"trace.json lists acceptance criterion {ac} more than once")
        elif not criterion_fields(found[0]):
            problems += [f"{ac} names {test}, which is not in the suite in 3-test-cases.md"
                         for test in found[0]["tests"] if test not in suite]
            problems += [f"3-test-cases.md lists test {test} more than once"
                         for test in found[0]["tests"] if listed.count(test) > 1]
        else:
            problems += criterion_fields(found[0])
    return problems


def changed(rule_id: str, foundation: Path) -> int:
    trace = load("trace.json")
    req = next((r for r in trace["requirements"] if isinstance(r, dict) and r.get("id") == rule_id), None)
    if req is None:
        known = ", ".join(r["id"] for r in trace["requirements"] if isinstance(r, dict) and isinstance(r.get("id"), str))
        print(f"ERROR  {rule_id} is not in trace.json; known: {known}", file=sys.stderr)
        return 2
    problems = query_problems(req, trace)
    # The records the query reads must be read as a reader sees them, so a file the full check refuses stops it too.
    problems += [problem for path in sorted(HERE.rglob("*.md"))
                 for problem in unsupported(path.relative_to(HERE).as_posix(), path.read_text(encoding="utf-8"))]
    if problems:
        print(f"ERROR  cannot list what a change to {rule_id} invalidates: {'; '.join(problems)}; run verify.py",
              file=sys.stderr)
        return 2
    criteria = {ac["id"]: ac["tests"] for ac in trace["acceptance"] if isinstance(ac, dict) and ac.get("id") in req["acceptance"]}
    tests = [t for ac in req["acceptance"] for t in criteria[ac]]
    items = [i for i, (t, _) in expected_results().items() if t in tests]
    k = load("evidence/trials.json")["runs"][-1]["k"]
    update = set(req["must_appear_in"])
    records_citing = sorted(
        p.relative_to(HERE).as_posix() for p in HERE.rglob("*")
        if p.is_file() and p.suffix in {".md", ".json", ".py"} and p.name not in {"verify.py", "trace.json"}
        and p.relative_to(HERE).as_posix() not in update and mentions(p.read_text(encoding="utf-8"), rule_id)
    )
    repository_tests = []
    if (foundation / "tests").is_dir():
        for path in sorted((foundation / "tests").glob("*.py")):
            body = path.read_text(encoding="utf-8")
            if "worked-example" in body and mentions(body, rule_id):
                repository_tests.append(path.relative_to(foundation).as_posix())
    print(f"A change to {rule_id} ({req['summary']}) invalidates:")
    print(f"  Acceptance criteria: {', '.join(req['acceptance'])}")
    print(f"  Tests to re-run, {k} trials each: {', '.join(tests)}")
    print("  Evidence to record: a new run in evidence/trials.json; earlier runs stay as history")
    print(f"  Fixture items to re-check: {', '.join(items) if items else 'none; graded from transcripts'}")
    print("  Files to update together:")
    for name in req["must_appear_in"]:
        print(f"    {name}")
    print("    trace.json (this rule's summary and links)")
    print("  Repository tests that assert it:")
    for name in repository_tests or ["none"]:
        print(f"    {name}")
    print("  Approvals to give again:")
    for line in approvals_to_give_again(rule_id, trace):
        print(f"    {line}")
    print("  Records that cite it; keep them as history and write new ones instead of editing:")
    for name in records_citing:
        print(f"    {name}")
    print("  Before any stage above the current one (1-delegation-spec.json expansion_criteria):")
    for criterion in load("1-delegation-spec.json").get("expansion_criteria", []):
        print(f"    {criterion}")
    print("Then run verify.py again.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that the worked example is complete and consistent.")
    parser.add_argument("--changed", metavar="R-n", help="list what a change to this rule invalidates")
    parser.add_argument("--foundation", type=Path, default=HERE.parent,
                        help="the Foundation's root folder (default: the folder above this one)")
    args = parser.parse_args(argv)
    if args.changed:
        try:
            return changed(args.changed, args.foundation)
        except (OSError, KeyError, IndexError, ValueError, TypeError, AttributeError) as error:
            print(f"ERROR  cannot read the records to answer --changed ({type(error).__name__}: {error}); "
                  "run verify.py to see what is wrong", file=sys.stderr)
            return 2
    if not (args.foundation / TEMPLATE_CHECK).exists():
        print(f"ERROR  {args.foundation} does not look like the Foundation's root folder", file=sys.stderr)
        return 2
    return verify(args.foundation)


if __name__ == "__main__":
    # UTF-8 wherever the output goes, so a character in a file name or a quoted line cannot stop the report.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
