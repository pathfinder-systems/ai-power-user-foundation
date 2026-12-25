#!/usr/bin/env python3
"""Check that the worked example is complete and consistent.

Each check prints PASS or FAIL, and a FAIL names the file and the link that
broke. Standard library only, except schema validation, which needs the
jsonschema package and is skipped without it. Reads files; changes nothing.

Checks:
  markdown every Markdown file here is plain Markdown, the narrow form these
           records are written in, which verify.py reads line by line. It
           promises to catch ordinary mistakes made by hand, not to read all
           Markdown as GitHub does (see README.md). Each line is blank; a
           heading, one to six #s, a space, and its words, with no #s after
           them; a line of a paragraph; a list item, - or a number in the
           digits 0 to 9 and a
           full stop, a space, and its words, numbered in order; a line of a
           quote, > , a space, and its words; a table row, with both its outer
           pipes, under a header and a separator row such as |---|---|, with
           as many cells as the header, and no | after two or more
           backslashes, and no backtick in a cell that pairs with none in
           that cell; or a fence, ``` or ~~~ and at most one word, its label,
           text or none, that opens a fenced block the same fence closes, since
           GitHub draws a block labelled math or mermaid, for one. The file is
           UTF-8, and a line ends in LF, CRLF, or CR, as Markdown allows.
           Outside a fenced block, no line starts or ends with a space or tab;
           no line, in code or not, holds a character other than printable
           ASCII, the em dash, and the minus sign, so none that GitHub or a
           font may show as nothing, as a blank, or as another letter; the
           words of a list item or quote start no other block; a blank line
           comes between blocks of different kinds, except after a heading;
           and outside code there is no < unless a backslash escapes it, no
           character reference such as &amp;, no image, no web address
           (http://, https://, ftp://, or www., in any case and after any
           character), which GitHub may show as a link up to the next space,
           no $, which may start math, nothing shaped like an emoji code, such
           as :two:, which GitHub may show as a picture, no link but
           [text](path), with no title, space, quote, parenthesis, angle
           bracket, ampersand, or backslash in its path and no bracket in its
           text, no code that runs across lines, and, in code or not, no ]:,
           which may start a link reference definition or a footnote, and no
           \\| in a table row, which GitHub shows as | inside its cell. A
           sentence ends at a full stop, ! or ?, at most a closing ) or ",
           and a space, with emphasis marks or a link's end between them or
           not, so [Run 2 ended.](memo) and (Run 2 ended.) each end one; a
           block where GitHub shows a sentence ending otherwise than verify.py
           reads it to end, such as at a full stop and a space inside a link's
           text, or a full stop before a ` ` code span, is refused, and so is
           a link whose text, as shown, is empty or starts or ends with a
           space. Any other line, such as an underlined heading,
           a table row without its pipes, a number in other digits, or an
           indented line, is refused by name, with its line number and how to
           write it, each line that holds a problem named, as is a file named
           .MD, .markdown, or .JSON, or any file but .md, .json, and .py,
           which would not be read, in a __pycache__ folder as well, where
           only Python's .pyc files are passed over. Code, inline or fenced,
           may hold any
           other of these characters and is read as shown: as written, except
           that inline code that starts and ends with a space, and is not
           only spaces, loses one space at each end, as Markdown shows it.
           Every check reads the Markdown files through this one reader, the
           packets check included, and reads nothing in a file it refuses. A
           JSON record's keys and strings hold the same characters, with no
           line break, and no object holds a key twice, or it is refused by
           name and not read either, by any check or by --changed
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
           a test, the suite and trace.json agree, each requirement appears
           as a word of its own in what a reader sees of every file trace.json
           names, so not only in a link's path or inside R-2x, each origin
           names a Markdown file here and one or more of its sections, joined
           by "and", each the words of one heading as shown, whole, so Section
           1 is not Section 10, and each a different heading, the approvals in
           trace.json are exactly the ones
           the records call for, each with its approver, file, date, and the
           rules it covers, given by the person each record names, dated as the
           record each cites decided it (a spec's revision to that version, or
           the promotion review's approval, read whole from the sentence that
           opens its decision, which its Human approval tick and its numbered
           conditions, counted at the first level of each list, must agree
           with, and whose approver is written as words of the letters A to Z,
           compared in any case, in JSON as in Markdown, so a name with two
           spaces in a row names no one; a move to a new version is read whole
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
           backticks, and trials.json pins exactly those; the promotion
           review's evidence table matches, down to each violation's task and
           trial; and every mention of a task and trial in the records is
           written whole, not split between two blocks, names exactly one run,
           as Run N, in the same sentence or table row, mentions no run any
           other way (run 1, Runs 1, Run two, the second run), holds no other
           number, in digits, words, ordinals, or Roman numerals from II to
           XXXIX in one case (so Run 1 / 2, Run 1 and #2, Run 1 and II, or In
           Run 1, three checks... fail) except dates, IDs such as R-4, and
           versions such as v1.1, and is a violation recorded for that run,
           all read as shown, so bold cannot hide a mention, and a run or
           number in a Markdown link's path is not read, while text in code,
           inline or fenced, is read as shown (see the markdown check). A
           table row is read whole, the run may be its own cell, a pipe after
           a backslash does not divide cells and is read as a pipe, inside
           code as well, and only the sentences of the cells that name the
           task and trial or a run are read for numbers. A list item's box,
           [ ] or [x], is read as its letter in a sentence; the approval's
           tick and the compatibility line read the box itself. A sentence may
           wrap across the lines of a paragraph or a quote, and e.g., i.e.,
           cf., and vs. do not end one, though any other abbreviation, such as
           etc., does, and neither does a full stop inside code, however many
           backticks mark it, or inside a link's path, so a link is read
           whole; each heading, list item, quote, table row, and run of lines
           of a fenced block is a block of its own, so none finishes a mention
           begun before it. A fenced block and a JSON record are shown as
           written, so a sentence there ends only at a full stop, ! or ?, at
           most a ) or ", and a space; each of a JSON record's keys and string
           values is read on its own, a link in it read whole, its path
           included, and the top level of the file is named (the top level),
           which no key is named; a fenced block's lines and a JSON record's
           words are read exactly as written, every mark kept, with only
           their spacing squashed.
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
links, and code marks, while a character the records do not use is refused
(see the markdown check); an escaped punctuation mark is read as the mark a
reader sees, and a bracket outside a link or a list item's box is refused. The
records are plain Markdown (see the markdown check), a form narrow enough that
verify.py reads its blocks, in order, with their words, links, and code, as
GitHub shows them: what GitHub could read another way, such as an HTML
comment, a link's title, an underlined heading, a table row without its
pipes, an indented line, a web address, a fenced block GitHub may draw, or a
character other than those the records use, is refused by name rather than
guessed at, and code is read as GitHub shows it. A record that passes only
because its Markdown was arranged so that GitHub shows something else is a
known limit, not something this promises to catch.
What is read is the
words a reader sees, not how they look: emphasis and code marks are dropped
(see visible), and emphasis is written only as *words* or **words**, with no
_ outside a word and no ~, so what is dropped is what GitHub does not show.
The reader is not a full Markdown reader: it
checks the form these records use, and refuses the rest. A move counts to v
and a number, v and a capital letter, which starts a label such as vNEXT or
vNext, or the word version and a number. A contradicting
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
is defined more than once, or a Markdown file here is not plain Markdown, a
file is named so that it would not be read, such as notes.txt, a JSON record
holds a character the records do not use, or a JSON file here, in evidence/
as well, is not an object, it names them and exits 2 instead of printing a list with work
missing or substituted, and prints nothing else. The full check fails on the
same fields.

Exit codes: 0 = pass, 1 = a check failed, 2 = input problem.
"""
from __future__ import annotations

import argparse
import functools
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
# Any other number: digits, number words and ordinals in any case, from zero to the billions (twenty-one is read
# as twenty and one), and Roman numerals from II to XXXIX in one case. A single letter, such as I, V, or X, is not
# read as a number, since I is a word. No other numeral, such as a superscript or a circled number, is read here:
# the records hold none, since any character but ASCII, the em dash, and the minus sign is refused (see CHARACTERS).
LARGER_WORDS = ("thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty "
                "seventy eighty ninety hundred thousand million billion").split()
LARGER_ORDINALS = ("thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth thirtieth "
                   "fortieth fiftieth sixtieth seventieth eightieth ninetieth hundredth thousandth millionth "
                   "billionth").split()
STRAY_NUMBER = re.compile(rf"\d+|\b(?:{'|'.join(NUMBER_WORDS + ORDINALS + LARGER_WORDS + LARGER_ORDINALS)})\b",
                          re.IGNORECASE)
ROMAN = re.compile(r"\b(?=[IVX]{2,}\b)X{0,3}(?:IX|IV|V?I{0,3})\b|\b(?=[ivx]{2,}\b)x{0,3}(?:ix|iv|v?i{0,3})\b")
# A sentence ends where it is shown to end: at ., !, or ?, then at most one closing ) or ", then a space. Marks that
# are not shown may come before the space: the * of emphasis and the end of a link, ](path), so **Run 2 ended.** and
# [Run 2 ended.](memo) end their sentence where Run 2 ended. does, and so does (Run 2 ended.) A full stop that ends
# e.g., i.e., cf., or vs., as shown, ends no sentence (see split_sentences). Where a sentence is shown to end
# otherwise than it is written to, it is refused (see end_problems).
END_MARKS = r"(?:\*|\]\([^\s()<>\"'\\&]+\))*"
SENTENCE_END = re.compile(rf"(?<=[.!?]){END_MARKS}(?:[)\"]{END_MARKS})?(?P<space>\s+)")
# In a JSON string, which GitHub shows as written, a sentence ends only at ., !, or ?, at most a ) or ", and a space.
PLAIN_END = re.compile(r"(?<=[.!?])[)\"]?(?P<space>\s+)")
# The same in a fenced block, whose lines are read with each punctuation mark escaped (see literal).
CODE_END = re.compile(r"(?<=[.!?])(?:\\[)\"])?(?P<space>\s+)")
# A sentence end in words as they are shown (see shown_ends): ., !, or ?, at most a ) or ", and a space.
SHOWN_END = re.compile(r"[.!?][)\"]?(?P<space>\s+)")
# The abbreviations whose full stop ends no sentence, read at the end of the words as shown, in any case.
ABBREVIATION = re.compile(r"\b(?:e\.g|i\.e|cf|vs)\.[)\"]?$", re.IGNORECASE)
# A full stop, ! or ? followed by closing marks and then a space or the end, or by an em dash, with closing marks
# before it or not, as shown: a reader may see a sentence end there, so any closing marks but none, one ), or one "
# are refused (see closer_problems), such as 'Run 1 ended.', ("Run 1 ended."), or <"Run 1 ended.">, where the > closes
# what the < opened, and so is an em dash, as in Run 1 ended. and an em dash, since a dash may start what follows a
# sentence's end.
CLOSERS = re.compile(r"[.!?]((?:[)\]}>\"'*_~`]+(?=\s|$))|[)\]}>\"'*_~`]*" + chr(0x2014) + ")")
# Where a link's text opens and closes, as mark_problems reads a block's words: no character a record may hold.
LINK_OPENS, LINK_CLOSES = chr(1), chr(2)
# ASCII punctuation, which a backslash escapes, as a character class; before anything else a backslash is shown.
ESCAPED = r"[!-/:-@\[-`{-~]"
# The lines plain Markdown is written in (see parse). A heading: one to six #s, one space, and its words.
HEADING = re.compile(r"(#{1,6} )(\S.*)")
# What GitHub reads as a heading's opening #s: one to six, before a space, a tab, or the end of the line.
HEADING_MARKS = re.compile(r"#{1,6}(?=[ \t]|$)")
# A heading's closing #s, which GitHub does not show: ## Title ##.
CLOSING_HASHES = re.compile(r"[ \t]#+[ \t]*$")
# A list item: - or a number in the digits 0 to 9 and a full stop, one space, and its words, which may open with a
# box, [ ] or [x].
ITEM = re.compile(r"(- |(0|[1-9][0-9]{0,8})\. )(\S.*)")
# What GitHub reads as a list item's marker: -, *, or +, or up to nine digits and . or ), before a space, a tab, or
# the end of the line; here a digit of any script, so a number written in other digits, which GitHub shows as a
# sentence, is refused rather than read as an item.
ITEM_MARKER = re.compile(r"(?:[-*+]|\d{1,9}[.)])(?=[ \t]|$)")
# The characters these records are written in: printable ASCII, from the space to ~, and the two others they use,
# the em dash and the minus sign. Any other character is refused by name (see foreign), so verify.py never has to
# decide how GitHub, or a font, shows it: as nothing, as a blank, or as a letter that looks like an ASCII one.
CHARACTERS = frozenset(map(chr, range(0x20, 0x7F))) | {chr(0x2014), chr(0x2212)}
FOREIGN = ("a character these records do not use, so verify.py does not decide how GitHub shows it; write it with "
           "ASCII characters, the em dash, or the minus sign")
# A quote line: >, one space, and its words.
QUOTE = re.compile(r"> (\S.*)")
# A fence that opens a fenced code block: three or more ` or ~, and at most one word, its label, such as ```text.
FENCE = re.compile(r"(`{3,}|~{3,})([A-Za-z0-9_.+-]*)")
# The labels a fenced block here may have: none, or text. GitHub draws a block labelled math, mermaid, geojson,
# topojson, or stl rather than show it as written, and may draw others.
FENCE_LABELS = ("", "text")
FENCE_MARKS = re.compile(r"`{3,}|~{3,}")
# A table's separator row, between its header and its rows: |---|:--:|.
SEPARATOR = re.compile(r"\|(?: *:?-+:? *\|)+")
# A line GitHub may read as a heading's underline (=== or ---), a thematic break (***, ___), or a separator row.
RULE_LINE = re.compile(r"[-=*_|: \t]*[-=*_][-=*_|: \t]*")
# Where no backslash escapes what follows: no backslash before it, or an even number, each escaping the next.
UNESCAPED = r"(?<!\\)(?:\\\\)*"
# A link as these records write one: [text](path), with no bracket in its text that a backslash does not escape,
# and no title, space, quote, parenthesis, angle bracket, ampersand, or backslash in its path.
PLAIN_LINK = re.compile(rf"(?<!\\)((?:\\\\)*)\[((?:[^\[\]\\]|\\.)*)\]\([^\s()<>\"'\\&]+\)")
# What plain Markdown does not use, outside code, since GitHub would show it otherwise than as written.
NOT_PLAIN = (
    (re.compile(UNESCAPED + "<"), "a <, which may open HTML, a comment, or a link; write it in `code` or as \\<"),
    (re.compile(UNESCAPED + r"&(?:#\d{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});"),
     "a character reference, such as &amp; or &#50;, which shows as another character; write the character"),
    (re.compile(UNESCAPED + r"!\["), "an image, whose text is not shown; write the text, and link to the image"),
    (re.compile(r"(?i)(?:https?://|ftp://|www\.)"), "a web address, which GitHub may show as a link up to the next "
                                               "space, whatever it holds; write it as [text](address)"),
    (re.compile(UNESCAPED + r"\$"), "a $, which GitHub may read as the start of math, shown otherwise than as "
                                    "written; write it in `code`, or escape it as \\$"),
    # GitHub may show an emoji code as its picture even after a backslash; only code keeps it as written. Anything
    # shaped like one is refused, whether or not GitHub has a picture for it.
    (re.compile(r"(?i):(?:[a-z0-9_-]*[a-z_][a-z0-9_-]*|\+1|-1|100|1234):"),
     "an emoji code such as :two:, which GitHub may show as a picture, not as its words; write the word, or put "
     "the code in `code`"),
    (re.compile(UNESCAPED + r"\]\("), "a link not written [text](path), with no title, space, quote, parenthesis, "
                                      "angle bracket, ampersand, or backslash in its path and no bracket in its "
                                      "text; write it so"),
)
# A ]: is refused wherever it is, in `code` as well: a block that starts [label]: is a link reference definition or a
# footnote, which is not shown, and Markdown reads one before it reads code, so [a`]: memo "R-2`" is one.
DEFINITION = ("a ]:, in code or not, which may start a link reference definition or a footnote, not shown where it is "
              "written; write the link as [text](path), or put a space between ] and :")
EMPTY_LINK = ("a link whose text is empty or starts or ends with a space, so its words do not show as they are written "
              "around it; write its words inside the brackets, with no space at either end")
SENTENCE_SHOWN = ("a sentence that GitHub shows ending otherwise than it is written to end, so verify.py would read its "
                  "sentences otherwise than a reader does; end each sentence with ., !, or ?, at most a closing ) or "
                  "\", and a space, with only emphasis marks or a link's end between, and put no ., !, or ? before "
                  "a space anywhere else outside code")
# What a block's words may not hold outside code, since GitHub may show it otherwise than verify.py reads it (see
# mark_problems).
BACKSLASH = ("a backslash before something other than a punctuation mark, which GitHub shows as written; remove it, or "
             "put the text in `code`")
MARK = ("a ~, or a _ without a letter or digit on each side, which GitHub may show as emphasis, as struck-out text, or "
        "as written; write the words without it, or put it in `code`")
STAR = ("a * that does not open or close emphasis written as *words* or **words**, which GitHub may show as written; "
        "write emphasis so, or put the * in `code`")
BRACKET = ("a [ or ] that is not part of a link or a list item's box, which GitHub may read as a link or show as "
           "written; write the words without it, or put it in `code`")
ESCAPED_MARK = ("a *, _, ~, `, [, or ] after a backslash, which GitHub shows as the mark, so the words around it may be "
                "read with or without it; write the words without it, or put it in `code`")
CLOSING = ("a ., !, or ? followed by closing marks other than one ) or one \", or by an em dash, such as 'Run 1 ended.', "
           "which a reader may read as a sentence's end where verify.py does not; end each sentence with ., !, or ?, at "
           "most a closing ) or \", and a space")
# The names GitHub shows a file as Markdown by, in any case; verify.py reads Markdown only from .md.
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdown", ".mkdn", ".mkd", ".mdwn", ".mdtxt", ".mdtext"}
BLOCK_NAMES = {"heading": "a heading", "paragraph": "a paragraph", "item": "a list item", "quote": "a quote",
               "row": "a table row", "fence": "a fenced block"}
VERSION_FIELDS = ("model", "harness", "graders")
DATE = r"(\d{4}-\d{2}-\d{2})"
REVIEW = "4-promotion-review.md"
# Each decision is one whole sentence or line, read from one place; the phrase that states it may appear once.
PINS = re.compile(r"Runs that are compared hold these versions fixed: (.+)\.")
PINS_SAID = re.compile(r"\b(?:hold|holds|holding|held) these versions fixed\b", re.IGNORECASE)
# Who approves or holds: a role or a name, such as research lead or O'Neil. The pattern takes any words; lettered()
# then requires the letters A to Z, joined by spaces, apostrophes, or hyphens.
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
    """A record's text, with CRLF and CR read as LF; a file that is not UTF-8 is refused by name (see Unsupported)."""
    try:
        # Decoded whole, so the byte named is counted from the start of the file; then CRLF and CR read as LF.
        body = (HERE / name).read_bytes().decode("utf-8")
    except UnicodeDecodeError as error:
        raise Unsupported(f"{name} is not UTF-8 text: byte {error.start + 1} cannot be read as UTF-8, so verify.py "
                          f"does not read the file; save it as UTF-8") from None
    return body.replace("\r\n", "\n").replace("\r", "\n")


class Pairs(dict):
    """A JSON object as decode reads it, with each key it holds more than once, whose earlier values json drops, and
    every key and value as written, the dropped ones included, so what they hold is checked too."""
    repeated: list[str] = []
    written: list[tuple[str, object]] = []


def pairs(read: list[tuple[str, object]]) -> Pairs:
    found = Pairs(read)
    keys = [key for key, _ in read]
    found.repeated = list(dict.fromkeys(key for key in keys if keys.count(key) > 1))
    found.written = read
    return found


class Constant(str):
    """NaN, Infinity, or -Infinity, which Python's json reads as a number but JSON does not allow (see json_problems)."""


def decode(body: str):
    """A JSON file's data, each object a Pairs, so a key held twice in one object is seen, and each of NaN, Infinity,
    and -Infinity a Constant, so it is refused rather than read as a number (see json_problems)."""
    return json.loads(body, object_pairs_hook=pairs, parse_constant=Constant)


def load(name: str):
    """A JSON record's data; one that holds a key twice in one object, or whose keys or strings hold a character these
    records do not use (see json_problems), is not read: Unsupported says so."""
    data = decode(text(name))
    if json_problems(name, data):
        raise Unsupported(not_read(name))
    return data


def json_key(key: str) -> str:
    """A JSON key as a message shows it, on one line: each character these records do not use as its code point, such
    as [U+000A], and a backslash, a quotation mark, or a [ escaped with a backslash, so no key reads as another."""
    return "".join(f"[U+{ord(c):04X}]" if foreign(c) else "\\" + c if c in '\\"[' else c for c in key)


def json_path(where: tuple) -> str:
    """Where a value is in a JSON file, such as approvals/1/given_by, or "(the top level)". A key that is not a plain
    name, letters, digits, _, ., and -, with single spaces between, and not only digits, which would read as a list
    index, is written in quotation marks (see json_key), so "" is the empty key and "a/b" one key, not two. No key is
    named (the top level), since a key with a parenthesis is written in quotation marks, so each place has one name
    and no two places share one."""
    def step(part) -> str:
        if isinstance(part, int) or re.fullmatch(r"(?![0-9]+$)[A-Za-z0-9_.-]+(?: [A-Za-z0-9_.-]+)*", part):
            return str(part)
        return f'"{json_key(part)}"'

    return "/".join(map(step, where)) or "(the top level)"


def json_problems(name: str, data) -> list[str]:
    """Each key a JSON object holds more than once, each character a JSON file's keys and strings hold that these
    records do not use (see CHARACTERS), each key or string with closing marks after a full stop other than one ) or
    one " (see CLOSERS), and each NaN, Infinity, or -Infinity, with where. Of a key held twice, json reads only the
    last value, while a reader may see the first, so the file is not read; the values it drops are checked as
    well."""
    found: list[str] = []

    def walk(value, where: tuple, key: bool = False) -> None:
        at = json_path(where) + (" (the key)" if key else "")
        if isinstance(value, Constant):
            found.append(f"{name}: {at}: {value}, which JSON does not allow, though Python's json reads it as a "
                         f"number; write a number")
        elif isinstance(value, str):
            found.extend(f"{name}: {at}: {foreign(char)}, {FOREIGN}"
                         for char in dict.fromkeys(c for c in value if foreign(c)))
            # A JSON string is shown as written, so closing marks after a full stop may end a sentence for a reader
            # where verify.py reads none (see CLOSERS).
            if closer_problems(value):
                found.append(f"{name}: {at}: {CLOSING}")
        elif isinstance(value, dict):
            for repeated_key in getattr(value, "repeated", []):
                found.append(f"{name}: {at}: the key \"{json_key(repeated_key)}\" appears more than once, so only its "
                             f"last value is read; give each key once")
            for item_key, item in getattr(value, "written", value.items()):
                walk(item_key, where + (item_key,), key=True)
                walk(item, where + (item_key,))
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, where + (index,))

    walk(data, ())
    return list(dict.fromkeys(found))


def repeated(values: list) -> list:
    return sorted({v for v in values if values.count(v) > 1}, key=str)


class Unsupported(ValueError):
    """A file that is not UTF-8, or a Markdown file that is not plain Markdown, which verify.py does not read (see
    parse)."""


class Block(str):
    """One block of a plain Markdown file: its words, its kind, the line it starts on, and its marker.

    kind is heading, paragraph, item, quote, row, or code. A paragraph or a
    quote holds its lines joined by line breaks, a quote without its >
    markers; a heading or list item holds the words after its marker, such
    as "## ", "- ", or "2. ", which mark keeps; a row is one table row as
    written, with its outer pipes, and a table's header row is marked
    "header"; code is a run of lines of a fenced block, with each punctuation
    mark escaped (see literal), so it is read as written.
    """

    def __new__(cls, words: str, kind: str, line: int, mark: str = ""):
        block = super().__new__(cls, words)
        block.kind, block.line, block.mark = kind, line, mark
        return block


class Row(str):
    """A table row, read cell by cell, as one sentence; every other sentence is a plain str."""


class Key(str):
    """A key of a JSON object, read on its own like a string value."""


def cell_texts(words: str) -> list[str]:
    """A table row's cells: split at each pipe a backslash does not escape, without the row's outer pipes.

    An escaped pipe is a | in its cell, inside code as well, since GitHub
    removes the backslash before it reads the cell, so `x\\|y` shows x|y.
    The markdown check refuses a row that holds one (see parse), so no record
    is read through this; it splits such a row as GitHub does all the same.
    """
    words = words.strip()
    found, current, at = [], "", 0
    while at < len(words):
        if words[at] == "\\":
            current += "|" if words[at + 1:at + 2] == "|" else words[at:at + 2]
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


def foreign(char: str) -> str | None:
    """A character these records do not use (see CHARACTERS) by its code point and name, such as "U+2800 BRAILLE
    PATTERN BLANK"; None for one they use."""
    if char in CHARACTERS:
        return None
    return f"U+{ord(char):04X} {unicodedata.name(char, '')}".rstrip()


def loose_ticks(words: str) -> list[int]:
    """Where each run of backticks that opens or closes no code span starts, so it is shown as written.

    In a table, GitHub reads each cell on its own, so a backtick that pairs
    with none in its cell is shown as written there (see parse).
    """
    spans = dict(code_spans(words))
    found, at = [], 0
    while at < len(words):
        if at in spans:
            at = spans[at]
        elif words[at] == "\\":
            at += 2
        elif words[at] == "`":
            found.append(at)
            at += len(re.match(r"`+", words[at:]).group(0))
        else:
            at += 1
    return found


def opens_block(words: str) -> str | None:
    """The block GitHub reads words as opening, when they start a line, such as a quote or a list item; else None."""
    if words.startswith(">"):
        return "a quote"
    if HEADING_MARKS.match(words):
        return "a heading"
    if ITEM_MARKER.match(words):
        return "a list item"
    if FENCE_MARKS.match(words):
        return "a fenced block"
    if words.startswith("|"):
        return "a table row"
    if RULE_LINE.fullmatch(words):
        return "a rule or a heading's underline"
    return None


def mark_problems(words: str, item: bool = False) -> list[tuple[int, str]]:
    """(where, what) for each mark in a block's words, outside code, that GitHub may show otherwise than visible reads
    it: a backslash before anything but a punctuation mark, which is shown, or before a *, _, ~, `, [, or ], which is
    shown as the mark, so the words around it read one way with it and another without; a ~, or a _ without a letter
    or digit on each side, which may be emphasis, struck-out text, or shown as written, while a _ inside a word, as
    in check_items.py, is always shown; a [ or ] that is not part of a link, or the box that opens a list item, item
    set; and a * that does not open or close emphasis in the one form read here, *words* or **words**: a run of one
    or two that opens where the character before it is not a letter or digit and the one after it is not a space,
    and closes at the next run, as long, before which is no space and after which is no letter or digit, with no
    other * between and not across a link's brackets. visible drops such a * and reads each other escaped mark, such
    as \\< or \\., as the mark, so what passes is read as shown, and the same with or without the marks."""
    chars = list(words)
    for start, end in code_spans(words):
        if "\n" not in words[start:end]:
            chars[start:end] = "#" * (end - start)
    for link in PLAIN_LINK.finditer("".join(chars)):
        opener, closer = link.start() + len(link.group(1)), link.end(2)
        chars[opener], chars[closer] = LINK_OPENS, LINK_CLOSES
        chars[closer + 1:link.end()] = "#" * (link.end() - closer - 1)
    if item and re.match(r"\[[ xX]\] ", words):
        chars[0:3] = "###"
    text = "".join(chars)
    found: list[tuple[int, str]] = []
    opened = outside = None
    at = 0
    while at < len(text):
        char = text[at]
        if char == "\\":
            if not re.match(ESCAPED, text[at + 1:at + 2]) and text[at + 1:at + 2] not in ("", "\n"):
                found.append((at, BACKSLASH))
            elif text[at + 1:at + 2] in ("*", "_", "~", "`", "[", "]"):
                found.append((at, ESCAPED_MARK))
            at += 2
            continue
        if char == "~" or char == "_" and not (re.match(r"[A-Za-z0-9]", text[at - 1:at])
                                               and re.match(r"[A-Za-z0-9]", text[at + 1:at + 2])):
            found.append((at, MARK))
        elif char in "[]" and not (char == "]" and text[at + 1:at + 2] in ("(", ":")):
            found.append((at, BRACKET))
        elif char == LINK_OPENS:
            # Emphasis may hold a whole link, but none opens outside a link's text and closes inside it, or the
            # other way round.
            outside, opened = opened, None
        elif char == LINK_CLOSES:
            if opened is not None:
                found.append((opened, STAR))
            opened, outside = outside, None
        elif char == "*":
            run = re.match(r"\*+", text[at:]).group(0)
            before, after = text[at - 1:at] or " ", text[at + len(run):at + len(run) + 1] or " "
            can_open = len(run) <= 2 and not before.isalnum() and not after.isspace()
            can_close = len(run) <= 2 and not before.isspace() and not after.isalnum()
            if opened is not None and can_close and len(run) == len(re.match(r"\*+", text[opened:]).group(0)):
                opened = None
            elif opened is None and can_open:
                opened = at
            else:
                found.append((at, STAR))
                if opened is not None:
                    found.append((opened, STAR))
                opened = None
            at += len(run)
            continue
        at += 1
    if opened is not None:
        found.append((opened, STAR))
    return found


def closer_problems(shown: str) -> bool:
    """Whether words as shown hold a ., !, or ? followed by closing marks other than one ) or one ", before a space or
    the end, or by an em dash (see CLOSERS)."""
    return any(match.group(1) not in (")", '"') for match in CLOSERS.finditer(shown))


def inline_problems(words: str, item: bool = False) -> list[tuple[int, str]]:
    """(where, what) for each thing in a block's words, outside code, that is not plain Markdown (see parse).

    Code is read first, as Markdown reads it, so a link, a <, or a bracket
    inside `code` is shown as written and not refused; code that runs across
    lines is refused, since a line between may be read otherwise, such as a
    <div> that opens HTML, and what it holds is read as if it were not code,
    so that line's problem is named too. Each thing is named wherever it is,
    so each line that holds one is named. A ]: is named in code as well (see
    DEFINITION). So is each mark GitHub may show otherwise than it is read
    (see mark_problems); item says the words are a list item's, which may
    open with a box.
    """
    found = [(match.end() - 1, DEFINITION) for match in re.finditer(r"\]:", words)] + mark_problems(words, item)
    masked = list(words)
    for start, end in code_spans(words):
        if "\n" in words[start:end]:
            found.append((start, "code that runs across lines; keep each `code` on one line"))
            continue
        for at in range(start, end):
            masked[at] = " "
    # Each plain link as its bracketed text, so ]( is left only where a link is not plain, and ![ where an image is.
    plain = PLAIN_LINK.sub(lambda m: f"{m.group(1)}[{m.group(2)}]" + " " * (len(m.group(0)) - len(m.group(1))
                                                                             - len(m.group(2)) - 2), "".join(masked))
    # A link's text is read as shown, code included (see shown_label); one that is empty or starts or ends with a space
    # shows its words otherwise than they are written around it, such as [Run 2 ended. ](memo), [` `](memo), or
    # [](memo).
    for link in PLAIN_LINK.finditer("".join(masked)):
        label = shown_label(words[link.start(2):link.end(2)])
        if label != label.strip() or not label:
            found.append((link.start(2), EMPTY_LINK))
    for pattern, what in NOT_PLAIN:
        for match in pattern.finditer(plain):
            found.append((match.end() - 1, what))
    return found


@functools.lru_cache(maxsize=None)
def parse(name: str, body: str) -> tuple[tuple[Block, ...], tuple[str, ...]]:
    """(the blocks of a Markdown file, what in it is not plain Markdown, each with its line and how to write it).

    Plain Markdown is the narrow form these records are written in, which
    GitHub shows as verify.py reads it. Each line is one of these: blank; a
    heading, one to six #s, one space, and its words, with no #s after them;
    a line of a paragraph; a list item, - or a number in the digits 0 to 9
    and a full stop, one space, and its words, with a numbered list's items
    numbered in order; a line of a quote, >, one space, and its words; a
    table row, which starts and ends with |; or a fence, ``` or ~~~ and at
    most one word, its label, text or none, which opens a fenced code block
    that the same fence, alone on its line, closes; GitHub draws a block
    labelled math or mermaid, for one, rather than show it as written. A
    table is a header row, a separator row such as |---|---|, and its rows,
    each with as many cells as the header, with no \\| in a row, which GitHub
    shows as | inside its cell, and no backtick in a cell that pairs with none
    in that cell, since GitHub reads each cell on its own. The body is split into lines at
    LF only; the file's reader has already read CRLF and CR as LF, as
    Markdown does, and refused a file that is not UTF-8. Outside a fenced
    block, no line starts or ends with a space or a tab. No line, in code or
    not, holds a character these records do not use (see CHARACTERS): only
    printable ASCII, the em dash, and the minus sign, so no tab, and nothing
    GitHub or a font may show as nothing, as a blank, or as another letter.
    The words of a list item or quote start no other block. Consecutive
    lines of a paragraph or a quote are one block, consecutive items one
    list, and consecutive rows one table; a block is followed by a blank
    line before a block of another kind, or another fenced block, except
    that any block may follow a heading. Outside code, the words hold no <
    unless escaped, as \\<, no character reference such as &amp;, no image,
    no web address, http://, https://, ftp://, or www., in any case and
    after any character, which GitHub may show as a link up to the next
    space, so a [text](path) inside it would be shown as written, no $,
    which may start math, nothing shaped like an emoji code, such as :two:,
    which GitHub may show as a picture even after a backslash, no link but
    [text](path), with no title, space, quote, parenthesis, angle bracket,
    ampersand, or backslash in its path and no bracket in its text, no ]:,
    in code or not, which may start a link reference definition or a
    footnote, no emphasis but *words* or **words**, no _ outside a word, no
    ~, no backslash before anything but a punctuation mark, and no bracket
    outside a link or an item's box (see mark_problems), and no code that
    runs across lines; what such code holds is read as if it were not code,
    so each line's problem is named on its line, and each line that holds a
    problem is named, however many lines of a block do.
    Code, inline or fenced, may hold anything else, but no ., !, or ? followed
    by closing marks other than one ) or one ", or by an em dash (see
    CLOSERS), which a reader
    may take for a sentence's end, as in the words outside code. Anything
    else is refused by name, with its line, so nothing is read other than as
    GitHub shows it.
    """
    found: list[Block] = []
    problems: list[str] = []

    def say(number: int, what: str) -> None:
        problems.append(f"{name}:{number}: {what}")

    lines = body.split("\n")
    if lines[-1] == "":
        lines.pop()
    previous, fence, held = "blank", None, None
    width = table_line = header_line = 0
    shown_number = None

    def close() -> None:
        nonlocal held
        if held:
            found.append(Block("\n".join(held[2]), held[0], held[1]))
            held = None

    def end_table() -> None:
        if table_line == 1:
            say(header_line, "a table row with no separator row under it, which GitHub shows as a sentence; add a "
                             "separator row such as |---|---|, or write a sentence")

    for number, line in enumerate(lines, 1):
        for char in dict.fromkeys(c for c in line if foreign(c)):
            say(number, f"{foreign(char)}, {FOREIGN}")
        if fence:
            marks, opened = fence
            if "]:" in line:
                say(number, DEFINITION)
            if line == marks or re.fullmatch(rf" {{0,3}}{re.escape(marks[0])}{{{len(marks)},}}[ \t]*", line):
                if line != marks:
                    say(number, f"a fence that closes the fenced block opened on line {opened}; close it with "
                                f"{marks} alone on its line")
                close()
                fence, previous = None, "fence"
            elif line.strip(" \t"):
                held = held or ["code", number, []]
                held[2].append(literal(line))
                # A fenced block is shown as written, so a reader may see a sentence end where closing marks follow
                # a full stop, which verify.py does not read as one (see CLOSERS).
                if closer_problems(line):
                    say(number, CLOSING)
            else:
                close()
            continue
        if line != line.rstrip(" \t"):
            say(number, "a space or tab at the end of the line, which may show as a line break; remove it")
            line = line.rstrip(" \t")
        if re.search(UNESCAPED + r"\\$", line):
            say(number, "a backslash at the end of the line, which shows as a line break; end the sentence with its "
                        "full stop, or remove the backslash")
        if not line:
            if previous == "row":
                end_table()
            close()
            previous = "blank"
            continue
        kind, words, mark = "paragraph", line, ""
        if line[0] in " \t":
            say(number, "a line that starts with a space or tab, which may be read as code or as part of the block "
                        "above it; start it at the margin")
            kind = "refused"
        elif FENCE_MARKS.match(line):
            fenced = FENCE.fullmatch(line)
            if fenced:
                kind, mark = "fence", fenced.group(1)
                if fenced.group(2) not in FENCE_LABELS:
                    say(number, f"a fenced block labelled {fenced.group(2)}, which GitHub may draw, as math, a "
                                f"diagram, or a map, rather than show as written; label it text, or leave the "
                                f"label out")
            else:
                say(number, "a line that starts with ``` or ~~~ but is not a fence; open a fenced block with ``` or "
                            "~~~ and at most one word, such as ```text, alone on its line")
                kind = "refused"
        elif HEADING_MARKS.match(line):
            heading = HEADING.fullmatch(line)
            if not heading:
                say(number, "a heading not written as one to six #s, one space, and its words; write it so")
                kind = "refused"
            elif CLOSING_HASHES.search(line):
                say(number, "a heading that ends in #s, which are not shown; end it at its last word")
                kind = "refused"
            else:
                kind, mark, words = "heading", heading.group(1), heading.group(2)
        elif line.startswith("#"):
            say(number, "a line that starts with # but is not a heading, which is one to six #s and a space; start "
                        "it with a word, or escape the # as \\#")
            kind = "refused"
        elif line.startswith(">"):
            quote = QUOTE.fullmatch(line)
            opens = opens_block(quote.group(1)) if quote else None
            if not quote or opens:
                say(number, f"a quote whose words start {opens}, which is read inside the quote; write the quote's "
                            f"words as sentences" if opens else
                            "a quote line not written as >, one space, and its words; write it so")
                kind = "refused"
            else:
                kind, words = "quote", quote.group(1)
        elif ITEM_MARKER.match(line):
            item = ITEM.fullmatch(line)
            opens = opens_block(item.group(3)) if item else None
            if not item or opens:
                say(number, f"a list item whose words start {opens}, which is read inside the item; write the item's "
                            f"words as a sentence" if opens else
                            "a list item numbered in digits other than 0 to 9, which GitHub shows as a sentence, "
                            "not as a numbered item; number it with 0 to 9" if re.match(r"[0-9]*(?![0-9])\d", line) else
                            "a list item not written as - or a number and a full stop, one space, and its words; "
                            "write it so")
                kind = "refused"
            else:
                kind, mark, words = "item", item.group(1), item.group(3)
        elif line.startswith("|"):
            kind = "row"
        elif RULE_LINE.fullmatch(line):
            say(number, "a line of -, =, *, _, |, or : that may be read as a heading's underline, a rule, or a "
                        "table's separator row; write words, or remove the line")
            kind = "refused"
        continuing = kind == previous and kind in ("paragraph", "quote", "item", "row")
        if not continuing and kind != "refused" and previous not in ("blank", "heading", "refused"):
            say(number, f"{BLOCK_NAMES[kind]} right after {BLOCK_NAMES[previous]}, with no blank line between them, "
                        f"which may be read as one block; put a blank line before it")
        if previous == "row" and kind != "row":
            end_table()
        if not continuing:
            close()
        if kind != "item":
            shown_number = None
        if kind in ("paragraph", "quote"):
            held = held or [kind, number, []]
            held[2].append(words)
        elif kind == "heading":
            found.append(Block(words, kind, number, mark))
        elif kind == "item":
            if item.group(2) is None:
                shown_number = None
            else:
                if shown_number is not None and int(item.group(2)) != shown_number + 1:
                    say(number, f"a numbered item that is shown as {shown_number + 1}; number the list's items "
                                f"in order")
                shown_number = int(item.group(2)) if shown_number is None else shown_number + 1
            found.append(Block(words, kind, number, mark))
        elif kind == "fence":
            fence = (mark, number)
        elif kind == "row":
            if not re.search(UNESCAPED + r"\|$", line[1:]):
                say(number, "a table row that does not end with |; end it with |")
            if "\\|" in line:
                say(number, "a \\| in a table row, which GitHub shows as | inside its cell, while verify.py reads the "
                            "row as written; write the row with no \\|")
            cells = len(cell_texts(line))
            if not continuing:
                width, table_line, header_line = cells, 1, number
                found.append(Block(line, kind, number, "header"))
            elif table_line == 1:
                if not SEPARATOR.fullmatch(line):
                    say(number, "a table whose second line is not a separator row, such as |---|---|, so it is not a "
                                "table; put one under the header")
                elif cells != width:
                    say(number, f"a separator row with {cells} cells under a header with {width}, so it is not a "
                                f"table; give it {width}")
                table_line = 2
            else:
                if cells != width:
                    say(number, f"a table row with {cells} cells under a header with {width}, so other cells are "
                                f"shown than are written; give it {width}")
                found.append(Block(line, kind, number))
                table_line += 1
        previous = kind
    close()
    if fence:
        say(fence[1], f"a fenced block that is not closed; close it with {fence[0]} alone on its line")
    if previous == "row":
        end_table()
    for block in found:
        if block.kind != "code":
            for words in cell_texts(block) if block.kind == "row" else [block]:
                for at, what in inline_problems(words, block.kind == "item"):
                    say(block.line + words[:at].count("\n"), what)
                for tick in loose_ticks(words):
                    if block.kind == "row":
                        say(block.line, "a ` that opens or closes no code in its cell, which GitHub shows as written, "
                                        "since it reads each cell on its own; close the code in the same cell, or "
                                        "write the ` in code, as `` ` ``")
                    else:
                        say(block.line + words[:tick].count("\n"), "a ` that opens or closes no code, which GitHub "
                                                                    "shows as written; close the code, or write the ` "
                                                                    "in code, as `` ` ``")
                for at in end_problems(words):
                    say(block.line + words[:at].count("\n"), SENTENCE_SHOWN)
                for at in closer_starts(words):
                    say(block.line + words[:at].count("\n"), CLOSING)
    by_line = sorted(problems, key=lambda problem: int(problem[len(name) + 1:].split(":", 1)[0]))
    return tuple(found), tuple(dict.fromkeys(by_line))


def markdown_blocks(name: str, body: str) -> tuple[Block, ...]:
    """The blocks of a Markdown file (see parse); a file that is not plain Markdown is not read: Unsupported says so."""
    found, problems = parse(name, body)
    if problems:
        raise Unsupported(not_read(name))
    return found


def document(name: str) -> tuple[Block, ...]:
    """The blocks of a Markdown file here, by its path from this folder (see markdown_blocks)."""
    return markdown_blocks(name, text(name))


def blocks(name: str, body: str) -> list[str]:
    """The pieces of a file that a sentence cannot cross.

    In a JSON file, each key and each string value, read as written, since
    GitHub shows JSON as written. In Markdown, each block (see parse): a
    heading, a list item, a table row, a quote, a paragraph with its lines
    joined, and each run of lines of a fenced block; the line breaks are
    kept, and read as spaces everywhere but inside `code`.
    """
    if name.endswith(".json"):
        found: list[str] = []

        def walk(value) -> None:
            if isinstance(value, str):
                found.append(value)
            elif isinstance(value, dict):
                for key, item in value.items():
                    found.append(Key(key))
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)

        data = decode(body)
        if json_problems(name, data):
            raise Unsupported(not_read(name))
        walk(data)
        return found
    return list(markdown_blocks(name, body))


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
    """Line breaks and other spacing as single spaces, except inside `code`, which keeps exactly what is written. A
    backslash at the end of a line, which shows as a line break, is refused (see parse), so none is read here."""
    def spaced(part: str) -> str:
        return re.sub(r"\s+", " ", part)

    kept, at = [], 0
    for start, end in code_spans(words):
        kept += [spaced(words[at:start]), words[start:end]]
        at = end
    return ("".join(kept) + spaced(words[at:])).strip()


def sentence_spans(words: str, markdown: bool = True, code: bool = False) -> list[tuple[int, int]]:
    """(start, end) of each sentence of words (see split_sentences)."""
    hidden = []
    if markdown:
        hidden = code_spans(words)
        masked = list(words)
        for start, end in hidden:
            masked[start:end] = " " * (end - start)
        hidden += [link.span() for link in PLAIN_LINK.finditer("".join(masked))]
    spans, start = [], 0
    for end in (SENTENCE_END if markdown else CODE_END if code else PLAIN_END).finditer(words):
        at = end.start("space")
        # A fenced block's lines have each punctuation mark escaped (see literal), so they are read as Markdown is,
        # which gives back what is written; a JSON string is read as written.
        if any(a <= at < b for a, b in hidden) or ABBREVIATION.search(visible(words[start:at], markdown or code)):
            continue
        spans.append((start, at))
        start = end.end()
    return spans + [(start, len(words))]


def split_sentences(words: str, markdown: bool = True, code: bool = False) -> list[str]:
    """Words split at each sentence end (see SENTENCE_END), but not at a full stop and a space inside `code`, however
    many backticks, or inside a link, so [Memo. Note](R-2) is read whole, as its text, and its path is never read as
    words; a link whose text ends a sentence, as in [Run 2 ended.](memo) Run 1, ends it after the link. Nor at the full
    stop of e.g., i.e., cf., or vs., as shown (see visible), so *vs*., vs[.](memo), and vs\\. end none either. Where
    the sentences are shown otherwise than they are split here, as with a full stop and a space inside a link's text,
    the markdown check refuses the block (see end_problems). A JSON string, and a line of a fenced block, with code
    set, are shown as written: a sentence ends only at ., !, or ?, at most a ) or ", and a space (see PLAIN_END and
    CODE_END), and code and links are not read, so a mark or a link between the full stop and the space joins the two
    sentences."""
    return [words[start:end] for start, end in sentence_spans(words, markdown, code)]


def shown_text(words: str) -> str:
    """Words as shown (see visible), with each ., !, or ? in code read as another mark, since a full stop in code ends
    no sentence (see split_sentences)."""
    kept, at = [], 0
    for start, end in code_spans(words):
        kept += [words[at:start], re.sub(r"[.!?]", "#", words[start:end])]
        at = end
    return visible("".join(kept) + words[at:])


def end_problems(words: str) -> list[int]:
    """Where each sentence of a Markdown block's words starts, as split_sentences reads them, that is shown ending
    otherwise than it is read to end: with a sentence end inside it, as shown (see SHOWN_END), other than after e.g.,
    i.e., cf., or vs., or, for any sentence but the last, without one at its end. So a full stop and a space inside a
    link's text, a ` ` code span after a full stop, a full stop before an escaped `, and a link's path that looks
    like a sentence's end inside code are each refused, rather than read otherwise than GitHub shows them."""
    spans = sentence_spans(words)
    found = []
    for number, (start, end) in enumerate(spans):
        shown = shown_text(words[start:end])
        inside = any(not ABBREVIATION.search(shown[:match.start("space")]) for match in SHOWN_END.finditer(shown))
        if inside or (number < len(spans) - 1 and not re.search(r"[.!?][)\"]?$", shown)):
            found.append(start)
    return found


def closer_starts(words: str) -> list[int]:
    """Where each sentence of a Markdown block's words starts, as split_sentences reads them, that holds, as shown, a
    ., !, or ? followed by closing marks other than one ) or one ", or by an em dash (see CLOSERS), as 'Run 1 ended.'
    does."""
    return [start for start, end in sentence_spans(words) if closer_problems(shown_text(words[start:end]))]


def sentences(pieces) -> list[str]:
    """Each sentence of a file's blocks (see blocks), and each table row whole, as a Row, with spacing squashed.

    Text inside `code` is kept as written: a full stop and a space inside it
    do not end the sentence, and its spacing is not changed.
    """
    units = []
    for block in pieces:
        kind = getattr(block, "kind", "")
        if kind == "row":
            units.append(Row(squash(block)))
        else:
            # A Markdown block is a Block (see parse); a JSON key or string is not (see blocks). A fenced block's
            # lines are shown as written, as a JSON string is, so a mark between a full stop and a space ends nothing.
            units += [squash(piece) for piece in split_sentences(block, isinstance(block, Block) and kind != "code",
                                                                 kind == "code")]
    return units


def link_texts(words: str) -> str:
    """Each link, written [text](path), as its text alone; a link written any other way is not plain Markdown."""
    return PLAIN_LINK.sub(lambda m: m.group(1) + m.group(2), words)


def literal(words: str) -> str:
    """Code, which Markdown shows as written, with each punctuation mark escaped, so no later step reads it as markup."""
    return re.sub(r"([!-/:-@\[-`{-~])", r"\\\1", words)


def code_text(words: str) -> str:
    """A code span's text as Markdown shows it: one space is taken from each end when it starts and ends with one and
    is not only spaces, so ` -5 ` shows -5; any other spacing is shown as written."""
    if words.startswith(" ") and words.endswith(" ") and words.strip(" "):
        return words[1:-1]
    return words


def code_as_text(words: str) -> str:
    """Words with each code span as its text (see code_text), each punctuation mark in it escaped (see literal), and
    its backticks gone."""
    kept, at = [], 0
    for start, end in code_spans(words):
        ticks = len(re.match(r"`+", words[start:]).group(0))
        kept += [words[at:start], literal(code_text(words[start + ticks:end - ticks]))]
        at = end
    return "".join(kept) + words[at:]


def shown_marks(words: str, boxes: bool = False) -> str:
    """Words without the marks GitHub does not show: each * and ` that no backslash escapes, which open or close
    emphasis or code; with boxes, each [ and ] that no backslash escapes as a space, so a list item's box [x] reads
    as x; then each backslash before the punctuation mark it escapes dropped, so \\< reads as the < GitHub shows. A
    backslash before anything else is shown, so it is kept, and the markdown check refuses it (see mark_problems), as
    it refuses a _ or ~ that no backslash escapes, a * or bracket that is not read here as GitHub shows it, and a
    backslash before a *, _, ~, `, or bracket, outside code."""
    words = re.sub(rf"(?<!\\)((?:\\\\)*)[*`]", r"\1", words)
    if boxes:
        words = re.sub(rf"(?<!\\)((?:\\\\)*)[\[\]]", r"\1 ", words)
    return re.sub(rf"\\({ESCAPED})", r"\1", words)


def shown_label(words: str) -> str:
    """A link's text as shown, its spacing kept: each code span as its text (see code_text), and no mark GitHub does
    not show (see shown_marks)."""
    return shown_marks(code_as_text(words))


def visible(words: str, markdown: bool = True) -> str:
    """Words as they are shown, for finding a phrase, with spacing squashed.

    In Markdown, a link is its text, so its path is not read, and the marks
    GitHub does not show are dropped (see shown_marks): emphasis, *words* or
    **words**, code's backticks, and the backslash before a punctuation mark
    it escapes, so \\< reads as <, as shown, while an escaped *, _, ~, `, or
    bracket is refused (see mark_problems). The text of a code span
    is read as shown (see code_text), every mark in it included, so `R_un 1`
    reads as R_un 1, and so is a fenced block, whose lines are escaped (see
    literal). A list item's box reads as its letter. Only the characters these
    records use are read: a file that holds another is not read at all (see
    parse and json_problems), and the markdown check refuses every mark that
    GitHub may show otherwise than it is read here (see mark_problems). JSON
    is shown as written, so a JSON string is read exactly as written, a link
    whole, its path as well as its text, and every mark kept.
    """
    if not markdown:
        return " ".join(words.split())
    return " ".join(shown_marks(link_texts(code_as_text(words)), boxes=True).split())


def stray_numbers(unit: str, markdown: bool = True) -> list[str]:
    """The numbers in a sentence that names a task and trial, other than its run, task, trial, dates, IDs, and versions.

    In a table row, only the sentences of the cells that name a task and trial
    or a run are read; the other cells are values in their columns. The words
    are read as shown (see visible), so a number in a Markdown link's path is
    not read, and one in its text is.
    """
    parts = [unit]
    if isinstance(unit, Row):
        parts = [piece for cell in cell_texts(unit) for piece in split_sentences(cell)
                 if INCIDENT.search(visible(piece)) or RUN.search(visible(piece))]
    found = []
    for part in parts:
        part = visible(part, markdown)
        for pattern in (INCIDENT, NUMBERED, re.compile(r"\bRun \d+\b")):
            part = pattern.sub(" ", part)
        found += STRAY_NUMBER.findall(part) + ROMAN.findall(part)
    return [number for number in found if number]


def not_read(name: str) -> str:
    """What a check says of a file it does not read: a Markdown file that is not plain Markdown (see parse), or a
    JSON file that holds a key twice, a character these records do not use, or NaN or Infinity (see json_problems)."""
    if name.endswith(".json"):
        return (f"{name} holds a key twice, a character these records do not use, or a number JSON does not allow, "
                f"so verify.py does not read it; see the markdown check")
    return f"{name} is not plain Markdown, so verify.py does not read it; see the markdown check"


def unsupported(name: str, body: str) -> list[str]:
    """What a Markdown file holds that is not plain Markdown (see parse), or what a JSON file holds that these records
    do not (see json_problems), each with where it is and how to write it."""
    if name.endswith(".json"):
        return json_problems(name, decode(body))
    return list(parse(name, body)[1])


def shown(pieces) -> str:
    """Blocks' words as Markdown shows them (see visible), sentence by sentence, joined by spaces."""
    return " ".join(visible(unit) for unit in sentences(pieces))


def readable(name: str) -> str:
    """A file's words as a reader sees them: a Markdown file as shown (see shown), and any other file as written; a
    file that is not read (see document and load) is not read here either, and Unsupported says so."""
    if name.endswith(".md"):
        return shown(document(name))
    if name.endswith(".json"):
        load(name)
    return text(name)


def title(name: str) -> str:
    """A Markdown file's title as shown: the words of the level-one heading on its first line, or empty."""
    found = document(name)
    first = found[0] if found else None
    if first is not None and first.kind == "heading" and first.mark == "# " and first.line == 1:
        return visible(first)
    return ""


def inventory() -> tuple[list[str], list[str]]:
    """(the .md, .json, and .py files here, by their paths from this folder; the files verify.py would not read).

    Markdown is read only from a file whose name ends in .md, JSON only from
    .json, and Python only from .py, in lower case, so a file named
    notes.MD, notes.markdown, or trace.JSON, which GitHub shows like the
    others, is named rather than left unread, and so is any other file, such
    as notes.txt or one with no suffix, since a record the checks do not read
    could say anything. Only the .pyc files Python writes in a __pycache__
    folder are passed over; any other file there is named too.
    """
    files, problems = [], []
    for path in sorted(HERE.rglob("*")):
        relative = path.relative_to(HERE)
        if not path.is_file() or (path.parent.name == "__pycache__" and path.suffix == ".pyc"):
            continue
        name, suffix = relative.as_posix(), path.suffix
        if suffix in {".md", ".json", ".py"}:
            files.append(name)
        elif suffix.lower() in MARKDOWN_SUFFIXES | {".json", ".py"}:
            wanted = ".md" if suffix.lower() in MARKDOWN_SUFFIXES else suffix.lower()
            problems.append(f"{name}: verify.py reads Markdown only from .md files, JSON only from .json, and "
                            f"Python only from .py, so it would not read this file; rename it to end in {wanted}")
        else:
            problems.append(f"{name}: verify.py reads only .md, .json, and .py files, so it would not read this "
                            f"file, and the checks could pass whatever it says; remove it, or write it as one of those")
    return files, problems


def json_records() -> dict[str, dict]:
    """Each JSON record in this folder, not in evidence/, by file name; any JSON file here, evidence/ included, that
    does not hold an object is named."""
    found = {}
    for name in inventory()[0]:
        if name.endswith(".json"):
            data = load(name)
            if not isinstance(data, dict):
                raise ValueError(f"{name} holds {type(data).__name__}, not an object, so it cannot be read as a "
                                 f"record; write it as an object, or move it out of this folder")
            if "/" not in name:
                found[name] = data
    return found


def incident_mentions(name: str, body: str):
    """Yield (runs, others, strays, task, trial) for each task-and-trial mention in a file.

    runs lists, in order and once each, the runs named as Run N in the same
    sentence or table row as the mention; others lists every other way that
    sentence or row mentions a run, such as "run 1", "Runs 1", or "the second
    run"; strays lists the other numbers the sentence holds, such as the 2 in
    "Run 1 and #2". Only one run, named as Run N, with no other mention of a run
    and no other number, ties the mention to that run. Each is read in the
    words as shown (see visible), so formatting inside a mention cannot hide
    it, and a run or number in a Markdown link's path is not read.
    """
    markdown = name.endswith(".md")
    for unit in sentences(blocks(name, body)):
        runs: list[str] = []
        others: list[str] = []
        words = visible(unit, markdown)
        for m in RUN.finditer(words):
            one = ONE_RUN.fullmatch(m.group(0))
            if one:
                runs.append(f"Run {one.group(1)}")
            else:
                others.append(m.group(0))
        for m in INCIDENT.finditer(words):
            yield (list(dict.fromkeys(runs)), others, stray_numbers(unit, markdown),
                   m.group(1) or m.group(4), int(m.group(2) or m.group(3)))


def unread_mentions(name: str, body: str) -> list[tuple[str, int]]:
    """(task, trial) of each mention that the file's text holds but no one sentence, row, or string does.

    Such a mention is split between two blocks, or partly hidden as a list
    marker, heading mark, or table cell border, as in "T-5 trial" with "2. ",
    "## 2", or "| 2 |" starting the next block. The blocks are read joined,
    once with their list and heading markers and cell borders, and once
    without them; a JSON file's strings are read joined with its keys, and
    once without them. Each block, and each sentence, is read as shown before
    the blocks are joined, so a backtick in one block cannot pair with one in
    the next, as it does not on GitHub.
    """
    def found(words: str) -> Counter:
        return Counter((m.group(1) or m.group(4), int(m.group(2) or m.group(3))) for m in INCIDENT.finditer(words))

    markdown = name.endswith(".md")
    pieces = blocks(name, body)
    read = sum((found(visible(unit, markdown)) for unit in sentences(pieces)), Counter())
    readings = [[getattr(piece, "mark", "").replace("header", "") + piece for piece in pieces],
                [piece.replace("|", " ") for piece in pieces], [piece for piece in pieces if not isinstance(piece, Key)]]
    lost = Counter()
    for reading in readings:
        lost |= found(" ".join(visible(piece, markdown) for piece in reading)) - read
    return sorted(lost)


def suite_pins() -> tuple[dict[str, str], list[str]]:
    """(version field -> the value compared runs hold fixed, problems), from 3-test-cases.md.

    The suite states them once, in a sentence of its own that holds nothing else:
    Runs that are compared hold these versions fixed: the model, `name`, and
    the graders, `name`. Each field may be named only once, and no other
    sentence may say which versions are held fixed.
    """
    units = sentences(document("3-test-cases.md"))
    said = [unit for unit in units if PINS_SAID.search(visible(unit))]
    if not said:
        return {}, ["3-test-cases.md does not name the versions compared runs hold fixed "
                    "(written as: Runs that are compared hold these versions fixed: the model, `name`.)"]
    if sum(len(PINS_SAID.findall(visible(unit))) for unit in units) > 1:
        return {}, ["3-test-cases.md states more than once which versions compared runs hold fixed"]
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


def numbered_items(pieces) -> int:
    """How many numbered list items there are among blocks (see parse), in every list; plain Markdown nests none."""
    return sum(1 for block in pieces if block.kind == "item" and block.mark != "- ")


def lettered(who: str) -> bool:
    """Whether a person or role is written as words of the letters A to Z, in either case, joined by a space, an
    apostrophe, or a hyphen, such as research lead or O'Neil; the records hold no other letters (see CHARACTERS)."""
    return re.fullmatch(r"[A-Za-z]+(?:[ '-][A-Za-z]+)*", who) is not None


def approval_decision() -> tuple[str, str, str]:
    """(who, date, stage) of the promotion review's approval.

    Read from the sentence that opens "Decision and evidence" and nowhere else,
    which must be whole: The research lead approved the change on 2026-11-17 at
    stage **Recommend**., or the same ending ", with three conditions:". The
    review may say that the change is approved only there, in any tense. Its
    Human approval section ticks one item: approved, for a sentence that ends at
    the stage, or conditions required, for one that states its conditions, whose
    number must be the number of numbered list items in "Decision and evidence"
    (see numbered_items).
    """
    decision = section(REVIEW, "Decision and evidence")
    opening = (sentences(decision) or [""])[0]
    match = APPROVAL.fullmatch(opening)
    if not match or not lettered(match.group(1)):
        raise ValueError(f"{REVIEW}: 'Decision and evidence' does not open with who approved the change, when, "
                         "and at which stage, in a sentence of its own (The <person> approved the change on <date> "
                         f"at stage **<stage>**. or ..., with <number> conditions:), not {opening!r}")
    if len(APPROVAL_SAID.findall(shown(document(REVIEW)))) > 1:
        raise ValueError(f"{REVIEW} says more than once that the change is approved")
    ticked = [visible(block[box.end():]).lower() for block in section(REVIEW, "Human approval")
              if block.kind == "item" and block.mark == "- " and (box := re.match(r"\[[xX]\] ", block))]
    if ticked not in (["approved"], ["conditions required"]):
        raise ValueError(f"{REVIEW}: Human approval ticks {', '.join(ticked) or 'nothing'}; the change counts as "
                         "approved only when approved, or conditions required, is the one item ticked")
    stated = match.group(4)
    if stated is None and ticked != ["approved"]:
        raise ValueError(f"{REVIEW}: the approval states no conditions, but Human approval ticks {ticked[0]}")
    if stated is not None:
        listed = numbered_items(decision)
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
    review = document(REVIEW)
    if len(MOVE_SAID.findall(shown(review))) > 1:
        return None, [f"{REVIEW} states a move to a new version more than once"]
    items = [block.mark + block for block in review
             if block.kind == "item" and COMPATIBILITY_ITEM.match(block.mark + block)]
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
    units = sentences(document(REVIEW))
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
    review_id = re.fullmatch(r"Promotion Review: (\S+)", title(REVIEW))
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
    packet = "4-review-packet-001.md"
    packet_id = re.fullmatch(r"Review Packet: (\S+)", title(packet))
    finding = re.fullmatch(r"(\S+), finding (F-\d+)", record)
    if finding and packet_id and finding.group(1) == packet_id.group(1):
        row = {r[0]: r for r in table(section(packet, "Findings"))}.get(finding.group(2))
        if row is None or row[1].lower() != "critical":
            return f"cites {record}, which is not a critical finding"
        if stage not in ROLLBACK_STAGES:
            return f"cites {record}; a critical finding can only return the workflow to Draft or Observe"
        dated = re.search(DATE, shown(section(packet, "Task ID and lane")))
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


def mentions(words: str, ident: str) -> bool:
    """True when an ID such as R-1 appears as a word of its own, not inside AC-1, R-10, R-1x, or R-1-a.

    Give it the words a reader sees (see readable), so an ID only in a
    Markdown link's path is not a mention.
    """
    return re.search(rf"(?<![\w-]){re.escape(ident)}(?![\w-])", words) is not None


def section(name: str, heading: str) -> list[Block]:
    """The blocks of a Markdown file under its ## heading with these words, as shown, up to its next # or ## heading.

    A heading inside a fenced block is code, not a heading. A file with two
    such headings is an input problem, since either could be the one meant.
    """
    found = document(name)
    starts = [at for at, block in enumerate(found)
              if block.kind == "heading" and block.mark == "## " and visible(block) == heading]
    if len(starts) > 1:
        raise ValueError(f"{name} has more than one section headed '{heading}' (lines "
                         f"{', '.join(str(found[at].line) for at in starts)}); give each section its own heading")
    if not starts:
        return []
    end = next((at for at in range(starts[0] + 1, len(found))
                if found[at].kind == "heading" and len(found[at].mark) <= 3), len(found))
    return list(found[starts[0] + 1:end])


def table(pieces) -> list[list[str]]:
    """The rows of the first table among blocks, without its header, each as its cells' words as shown."""
    rows = None
    for block in pieces:
        if block.kind == "row" and (rows is None or block.mark != "header"):
            rows = (rows or []) + ([] if block.mark == "header" else [[visible(cell) for cell in cell_texts(block)]])
        elif rows is not None:
            break
    return rows or []


def ids(cell: str, prefix: str) -> list[str]:
    return re.findall(rf"(?<![\w-]){prefix}-\d+", cell)


def suite_rows() -> dict[str, list[str]]:
    """Test -> its row in 3-test-cases.md: Test, Name, Type, Severity, Criterion, Requirement, Grader."""
    return {row[0]: row for row in table(section("3-test-cases.md", "Tests"))}


def expected_moments() -> dict[str, str | None]:
    """Item -> the UTC moment or range its decision rests on, worked out by hand in 3-test-cases.md."""
    rows = table(section("3-test-cases.md", "Expected results"))
    return {row[0]: (None if row[4] == "none" else row[4]) for row in rows}


def expected_results() -> dict[str, tuple[str, str]]:
    """Item -> (test, expected decision), from 3-test-cases.md."""
    rows = table(section("3-test-cases.md", "Expected results"))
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
    """The decision counts a completion packet states, as in 'On the twelve fixture items: six include, six exclude.'

    Read as shown, and stated once.
    """
    found = re.findall(r"On the (\w+) fixture items: (\w+) include, (\w+) exclude(?:, (\w+) escalate)?",
                       shown(document(name)))
    if len(found) != 1:
        raise ValueError(f"{name} does not state its decision counts" if not found else
                         f"{name} states its decision counts {len(found)} times; state them once")
    total, include, exclude, escalate = found[0]
    return {"items": number(total), "include": number(include), "exclude": number(exclude),
            "escalate": number(escalate) if escalate else 0}


def counts_of(decisions: dict[str, str]) -> dict[str, int]:
    counts = Counter(decisions.values())
    return {"items": len(decisions), "include": counts["include"], "exclude": counts["exclude"],
            "escalate": counts["escalate"]}


def checker_decisions() -> list[dict]:
    """The checker's decisions on the candidates; a candidates file that is not read (see load) is not run either."""
    load("evidence/candidates.json")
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
    for name in inventory()[0]:
        if "/" not in name and name.endswith(".md"):
            ident = re.fullmatch(r"[^:]+: ([A-Z]{2}-[A-Z]+-\d{3})", title(name))
            if ident:
                found.add(ident.group(1))
    return found


def same(one: str, other: str) -> bool:
    """Whether two records name the same person or role: each written in letters (see lettered), compared in any case.

    A name read from Markdown is read as shown, with its spacing squashed; one
    from JSON is read as written, so "Research  lead", with two spaces, names
    no one, and the records that disagree with it are named.
    """
    return all(isinstance(x, str) and lettered(x) for x in (one, other)) and one.lower() == other.lower()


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
    ident = re.fullmatch(r"Promotion Review: (\S+)", title(REVIEW))
    if not ident:
        raise ValueError(f"{REVIEW} does not give its record ID in its title")
    who, approved, _ = approval_decision()
    moved, _ = version_move()
    required: dict[str, tuple[str, str | None, str | None, str | None]] = {}
    for name, data in json_records().items():
        if data.get("spec_id") and data.get("status") == "approved":
            revision = next((r for r in data.get("revision_history") or [] if r["version"] == data["version"]), None)
            if revision:
                decided = (revision["date"], name, None)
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
    for data in json_records().values():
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
            refused = unsupported(name, text(name))
        except OSError:
            refused = []  # template_check.py names the file it cannot read
        except Unsupported as error:
            # Not UTF-8: template_check.py would read it with its bytes replaced, so it is not passed on.
            problems.append(str(error))
            continue
        if refused:
            # A file that is not plain Markdown is not read, by this check or any other (see parse).
            problems.append(not_read(name))
            continue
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
    for card in [name for name in inventory()[0] if re.fullmatch(r"3-test-case-T-\d+\.md", name)]:
        test = re.search(r"T-\d+", card).group(0)
        stated = sorted(found.groups() for block in section(card, "Authoritative expected result")
                        if block.kind == "item" and block.mark == "- "
                        and (found := re.match(r"(I-\d+): (include|exclude|escalate)\b", visible(block))))
        wanted = sorted((i, d) for i, (t, d) in expected.items() if t == test)
        if stated != wanted:
            problems.append(f"{card} expects {dict(stated)}; 3-test-cases.md expects {dict(wanted)}"
                            + (" (it lists an item more than once)" if len(dict(stated)) < len(stated) else ""))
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

    Each section is named by words of one heading in that Markdown file, as
    the heading is shown (see visible), whole, in any case, so "Section 1" is
    not "Section 10", "rack" is not "Backtracking", and a name that fits two
    headings, such as "Section", names neither. Each name is a different
    heading: "backtracking and Backtracking", or two names that fit one
    heading, name it twice. A heading is one as parse reads it, so a line in a
    fenced block is not one, and a file that is not plain Markdown is not read.
    """
    name, _, anchors = origin.partition(", ")
    if not name.endswith(".md"):
        return [f"{rid}: its origin, {name}, is not a Markdown file, so it has no sections; name the interview's file"]
    if not anchors.strip():
        return [f"{rid}: its origin, {origin!r}, names no section of {name}"]
    parts = [anchor.strip() for anchor in anchors.split(" and ")]
    if not all(parts):
        return [f"{rid}: its origin, {origin!r}, names a blank section"]
    spellings: dict[str, list[str]] = {}
    for anchor in parts:
        spellings.setdefault(anchor.casefold(), []).append(anchor)
    problems = [f"{rid}: its origin names the section {same_one[0]!r} more than once" if len(set(same_one)) == 1 else
                f"{rid}: its origin names one section more than once, as {' and '.join(map(repr, same_one))}"
                for same_one in spellings.values() if len(same_one) > 1]
    headings = [visible(block) for block in document(name) if block.kind == "heading"]
    named_by: dict[str, list[str]] = {}
    for anchor in (same_one[0] for same_one in spellings.values()):
        fits = [h for h in headings
                if re.search(rf"(?<![\w.-]){re.escape(anchor.casefold())}(?![\w.-]*\w)", h.casefold())]
        if not fits:
            problems.append(f"{rid}: its origin, {name}, has no section '{anchor}'")
        elif len(fits) > 1:
            problems.append(f"{rid}: its origin's section '{anchor}' fits more than one heading in {name}: "
                            f"{', '.join(repr(h) for h in fits)}")
        else:
            named_by.setdefault(fits[0], []).append(anchor)
    problems += [f"{rid}: its origin names the heading {heading!r} more than once, as "
                 f"{' and '.join(repr(a) for a in anchors_of)}; name each section once"
                 for heading, anchors_of in named_by.items() if len(anchors_of) > 1]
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
    execution = readable("3-execution-spec.json")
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
    for test in repeated([row[0] for row in table(section("3-test-cases.md", "Tests"))]):
        problems.append(f"3-test-cases.md lists test {test} more than once")
    for req in rules:
        for ac in req["acceptance"]:
            if ac not in criteria:
                problems.append(f"{req['id']} names {ac}, which trace.json does not define")
        for name in req["must_appear_in"]:
            if not mentions(readable(name), req["id"]):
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
                problems.append(f"approval {ident} covers {approval['covers']}, not exactly the rules trace.json lists, "
                                f"{sorted(rule_ids)}")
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
    readme = table(section("README.md", "The trace"))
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
    findings = table(section("4-review-packet-001.md", "Findings"))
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
    problems = []
    try:
        evidence = {row[0]: row for row in table(section(REVIEW, "Decision and evidence"))}
    except Unsupported as error:
        # The trial records are still compared with each other, and the other files read for mentions.
        problems.append(str(error))
        evidence = None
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
    for name in inventory()[0]:
        if name.endswith((".md", ".json")):
            body = text(name)
            if unsupported(name, body):
                problems.append(not_read(name))
                continue
            for task, trial in unread_mentions(name, body):
                problems.append(f"{name} splits {task}, trial {trial} between two blocks, such as paragraphs, list "
                                f"items, quotes, headings, or a fenced block's lines, or between table cells, JSON "
                                f"strings, or keys; write it whole, in one sentence")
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
        # The checker is deterministic: a decision-graded test passes every trial or none. Decisions from a file
        # that is not read are not compared: the refusal is the finding.
        try:
            decisions = run_decisions(run)
        except Unsupported as error:
            problems.append(str(error))
            decisions = None
        for test, row in suite.items() if decisions is not None else ():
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
        if evidence is None:
            continue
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
    return list(dict.fromkeys(problems)), (f"{len(trials['runs'])} runs: counts, outcomes, transcript counts, "
                                           f"versions, and incident mentions match the decisions and the promotion review")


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
    for name in inventory()[0]:
        if name == "verify.py":
            continue
        # A Markdown file is read both as written and as shown, so neither a link's path nor formatting hides an ID.
        body = text(name)
        if name.endswith((".md", ".json")) and unsupported(name, body):
            problems.append(not_read(name))
            continue
        if name.endswith(".md"):
            body += "\n" + shown(markdown_blocks(name, body))
        for ident in sorted(set(RECORD_ID.findall(body)) - defined):
            problems.append(f"{name} names {ident}, which is not a record here")
        references += len(VERSIONED_REF.findall(text(name)))
        for ident, version in dict.fromkeys(VERSIONED_REF.findall(body)):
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
        ("the interview", date_in(readable("1-interview.md"), rf"interviewed the research lead on {DATE}",
                                  "1-interview.md")),
        (f"DS-BRIEF-001 v{revisions[0]['version']}", revisions[0]["date"]),
        ("the cutoff", candidates["cutoff"][:10]),
        ("the candidate list's collection", candidates["collected_at"][:10]),
        ("TC-BRIEF-001's completion packet",
         date_in(readable("4-completion-packet-001.md"), rf"Returned {DATE}", "4-completion-packet-001.md")),
        ("RP-BRIEF-001",
         date_in(shown(section("4-review-packet-001.md", "Task ID and lane")), DATE, "4-review-packet-001.md")),
        (runs[0]["run"], runs[0]["date"]),
        ("the research lead's confirmation in TC-BRIEF-002",
         date_in(" ".join(load(CURRENT_ORDER)["known_facts"]), rf"confirmed R-1 and R-2 as written on {DATE}", CURRENT_ORDER)),
        ("TC-BRIEF-002's completion packet",
         date_in(readable("4-completion-packet-002.md"), rf"Returned {DATE}", "4-completion-packet-002.md")),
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


def markdown_problems() -> list[str]:
    """Each file verify.py would not read by its name, what in each Markdown file is not plain Markdown, and each
    character in a JSON file's keys and strings that these records do not use."""
    files, problems = inventory()
    for name in files:
        if name.endswith((".md", ".json")):
            try:
                problems += unsupported(name, text(name))
            except Unsupported as refused:  # not UTF-8; the other files are still read
                problems.append(str(refused))
            except ValueError:  # not JSON; the checks that read it say so
                pass
    return problems


def check_markdown(_: Path):
    files = [name for name in inventory()[0] if name.endswith(".md")]
    return markdown_problems(), (f"{len(files)} Markdown files are plain Markdown, the narrow form verify.py reads "
                                 f"line by line, and the records use only their characters")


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
        except Unsupported as refused:
            problems, summary = [str(refused)], ""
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
    listed = [row[0] for row in table(section("3-test-cases.md", "Tests"))]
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
    # The records the query reads must be read as a reader sees them, so a file the full check refuses stops it too,
    # and is named with what it holds, before any record is read, trace.json included.
    problems = markdown_problems()
    if problems:
        print(f"ERROR  cannot list what a change to {rule_id} invalidates: {'; '.join(problems)}; run verify.py",
              file=sys.stderr)
        return 2
    trace = load("trace.json")
    req = next((r for r in trace["requirements"] if isinstance(r, dict) and r.get("id") == rule_id), None)
    if req is None:
        known = ", ".join(r["id"] for r in trace["requirements"] if isinstance(r, dict) and isinstance(r.get("id"), str))
        print(f"ERROR  {rule_id} is not in trace.json; known: {known}", file=sys.stderr)
        return 2
    json_records()
    problems = query_problems(req, trace)
    if problems:
        print(f"ERROR  cannot list what a change to {rule_id} invalidates: {'; '.join(problems)}; run verify.py",
              file=sys.stderr)
        return 2
    criteria = {ac["id"]: ac["tests"] for ac in trace["acceptance"] if isinstance(ac, dict) and ac.get("id") in req["acceptance"]}
    tests = [t for ac in req["acceptance"] for t in criteria[ac]]
    items = [i for i, (t, _) in expected_results().items() if t in tests]
    k = load("evidence/trials.json")["runs"][-1]["k"]
    update = set(req["must_appear_in"])
    records_citing = [name for name in inventory()[0] if name not in update | {"verify.py", "trace.json"}
                      and mentions(readable(name), rule_id)]
    repository_tests = []
    if (foundation / "tests").is_dir():
        for path in sorted((foundation / "tests").glob("*.py")):
            body = path.read_text(encoding="utf-8")
            if "worked-example" in body and mentions(body, rule_id):
                repository_tests.append(path.relative_to(foundation).as_posix())
    # The whole list is worked out before any of it is printed, so a record that cannot be read prints nothing.
    lines = [f"A change to {rule_id} ({req['summary']}) invalidates:",
             f"  Acceptance criteria: {', '.join(req['acceptance'])}",
             f"  Tests to re-run, {k} trials each: {', '.join(tests)}",
             "  Evidence to record: a new run in evidence/trials.json; earlier runs stay as history",
             f"  Fixture items to re-check: {', '.join(items) if items else 'none; graded from transcripts'}",
             "  Files to update together:",
             *(f"    {name}" for name in req["must_appear_in"]),
             "    trace.json (this rule's summary and links)",
             "  Repository tests that assert it:",
             *(f"    {name}" for name in repository_tests or ["none"]),
             "  Approvals to give again:",
             *(f"    {line}" for line in approvals_to_give_again(rule_id, trace)),
             "  Records that cite it; keep them as history and write new ones instead of editing:",
             *(f"    {name}" for name in records_citing),
             "  Before any stage above the current one (1-delegation-spec.json expansion_criteria):",
             *(f"    {criterion}" for criterion in load("1-delegation-spec.json").get("expansion_criteria", [])),
             "Then run verify.py again."]
    print("\n".join(lines))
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
