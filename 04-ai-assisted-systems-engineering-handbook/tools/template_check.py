#!/usr/bin/env python3
"""Check a filled-in packet or task order against its template.

Reports template sections that are missing, sections left empty, sections that
still list two or more of the template's choices or hold a value that is not
one of them, checklist sections with no item ticked, decision checklists
without exactly one item ticked, placeholders such as TBD or TODO, text this
tool does not read for certain as GitHub shows it, and lines that look like
secrets. HTML comments do not count as content, except inside code, where
they are part of the example. Standard library only.
Read-only. Never prints anything that looks like a secret, in any output: file
names, paths, titles, and error messages are all redacted. An argument error
is rebuilt from the tool's own option names and shows nothing that was typed,
and an unreadable file is named by its argument (the document, the --template
file), not by the path typed for it. Text not read for certain is named by its
line number or its section, never by its words.

Two modes:

    draft (default)  only missing sections and possible secrets fail; the
                     rest are warnings, so a packet can be checked while it
                     is being written.
    --complete       the gate for finished work: empty sections, undecided
                     choices, checklists with nothing ticked, decisions
                     without exactly one tick, placeholders, and text not
                     read for certain also fail. Write "n/a" in a section
                     that does not apply. Use this mode in stop hooks and CI.

A template marks a checklist as a single decision by writing "Tick one." in
that section; the document must then tick exactly one of the template's items,
on exactly one line.

Wherever the template offers choices separated by " / ", the document must
take one of them in complete mode. For a section whose text starts with a line
of choices (for example "Complete / Blocked"), that is the section's first
line. For a table cell (for example "Yes / No", or the Status and Risk rows of
a metadata table), it is the same cell in a table that keeps the template's
header row, each cell written exactly as the template writes it, in plain
words, letter case and the spaces and tabs between words aside; a labeled row
such as Status must still be there, once, its label written the same way, so
Risk (actually Low), Risk?, and **Risk** are not the Risk row, and the row
whose value must be plain words is the row so read. With --complete, a header
or row label that may be read as the template's and is not it fails as not
read for certain: one whose words, or whose letters and digits as GitHub may
show them, are the template's, with or without notes in parentheses or
brackets, one inside another included, whatever marks, code, links, or
full-width letters are in it, such as Field (old), Risk?, Fie**ld**, R`is`k,
or Val`ue` (old). So does a header that holds the column that takes a choice
and at least one more of the template's, with a column added, left out, or
moved, so no such change keeps a table unread. When several named rows offer
the same choices, as in the audit's health scorecard, the table is a fixed
form: every named row must still be there, exactly once, and take one. A
single example row (S-001, or a blank label) marks a register, which may hold
any rows, each taking one. A choice may be followed by an explanation that
names none of the other choices: "Superseded by ADR-0012" passes, "Complete or
Blocked" does not. Not checked: choices offered in running text or a code
block (such as the task order's effort line), the first column of a table, a
table that was removed, and one whose header no longer has, in words that may
be read as the template's, both the column that takes a choice and another of
the template's.

TBD, TBC, TODO, FIXME, and XXX fail anywhere in a section's text, in capitals
and as whole words, whatever marks or zero-width characters are written
between their letters, so T**B**D, T\\*B\\*D, T_B_D, and T\\BD all fail; a
letter and the combining marks after it are taken apart first, as Unicode
decomposes them, so a mark that GitHub may show as part of a letter does not
change it, and a full-width letter is read as its plain letter. Each mark
GitHub may show or not, a *, ~, or backslash, an _ outside a word, a
zero-width, combining, or unassigned character, or a letter that shows as a
blank, and each end of `code`, is read at once as nothing and as a space, in
any mix, so p*TBD, plan~TBC, p*T**B**D, T`B`D, and x`y`TBD fail too, while an
_ inside a word only joins its letters, so my_TODO and TODO_LIST pass. To
mention one on purpose, put all of it in one `code` span that opens and closes
on one line, with any number of backticks, or in double quotes, straight or
curly, with nothing else inside them and no letter or digit against them
outside, "TBD", alongside other text; quotes around anything more, such as
"no/TBD" or "T**B**D", against a word, as in "ok"TBD"ok", or across table
cells, do not count, nor does a pair that is not one, since straight quotes
pair in order, as in "ok "TBD" ok", nor do single quotes, because they double
as apostrophes, nor backticks a backslash escapes, which are shown as written.
A link's path is not shown, so a placeholder there does not count. A letter
that only looks like another, such as a Cyrillic letter in place of a Latin
one, is read as itself, so a placeholder written with one is not found, and
what stands between $ signs, which GitHub may show as math, is read as
written. The worked example's records refuse both, but a packet may hold
prices and other languages, though a section with no letter from a to z and no
digit in it counts as empty. Text inside code blocks is never treated as a
placeholder. A section whose text is placeholders and nothing else fails, in
`code` or quotes or not.

The check is about completeness, not correctness: a packet can pass and still
be wrong. Text such as "see above", "as discussed", "pending", or "n/a"
passes, because only a reader can tell whether it points to real evidence or
whether a section really does not apply. A ticked decision cannot show that
its evidence supports it. Whether the evidence is enough stays with the named
reviewer.

What decides a section must be written so that this tool reads it exactly as
GitHub shows it; with --complete, anything else fails as not read for
certain, and the message says how to write it instead. A choice, such as
Status, is one line of plain words: a letter or a digit, then letters,
digits, spaces, the em dash, and . , ; : ' " ( ) / ? ! % + = # @ -, and
nothing else in its paragraph, so a blank line, a heading, a fence, or the
next section follows it. A table cell that takes a choice is plain words as
well. In a decision checklist, each item is written - [x] label or - [ ]
label, at most three spaces in, with a label in plain words that is one of
the template's, exactly as the template writes it, letter case and the spaces
between words aside, so approved? and approved (actually rejected) fail, and
the line after each is blank, a heading, a fence, or another item; a box in
any other form anywhere in the section, in a comment or on the section's label
line included, fails. In any other section, too, a box is written - [ ] label
or - [x] label, one to a line, with its label all on its line, so the line
after it is blank, a heading, a fence, or an item that starts with -, *, or
+ and has words, since a number, or a mark alone, may be part of the item
above it; so an item GitHub shows as a box is never left uncounted. A section
with a box in it holds no line indented outside code, other than a box item,
and no rule, since GitHub may show either inside an item or between items. A
checklist with nothing ticked passes only with words of explanation beside it,
and a section with none in it is empty: a line that shows no letter or digit,
such as [](), a lone #, >, or 1., or a character GitHub shows as nothing, is
no words, and neither a heading nor an image explains a checklist.

A heading or label that may be read as a section's name and is not written as
the template writes it fails, whatever is in it, such as ## Human approval
(example only), ## **Status**, ## St`at`us (old), ## Human approval?, ##
Status###, ## Status: Blocked, St**at**us: Blocked, **Status:** Blocked, or
**Status** alone on its line, and so does a section given twice, or one given
on the document's first line, which is read as its title. Every heading is
written with #s at the start of its line: a line of = or - right under a line
of text, which makes that text a heading, and a heading after spaces or inside
a quote or a list item, fail. A section's label starts its line as well, and
does not come right after a list item or a quote, or a line of either, which
GitHub may show it as part of. A name in a list item, a quote, a table, or
code is content of its section.

On any line, in code as well, a space other than a space or a tab, such as a
no-break space, which Markdown reads as text, not as a blank, and a control
character fail. Anywhere in the document, outside code, so do: a comment that
does not start a line and end one, alone; HTML, a link in < >, or any < with
something other than a space after it; a character reference such as &#66;; an
emoji code such as :x:, looked for as shown, so escaped colons count; a web
address written bare, such as https://, www., or ftp://, with a backtick or a
bracket in it, which GitHub may show as part of the address; a backtick that
opens or closes no code on its line, or in its table cell; a link inside a
link's text, and a ]( that starts no link this tool reads, such as one whose
path holds a backslash before anything but a punctuation mark, or a control
character, or starts with < and has no >; a link whose path or title runs onto
the next line, or holds a bracket, which may end a link or an image around it;
a ]:, which may start a link reference definition; a fence that opens code but
does not start its line, and a fence or a table row in a quote or a list item,
or four spaces or a tab in; a table whose first two rows do not start and end
with |, whose second row is not a delimiter row with a cell of - for each cell
of the header, or with a row of more cells than the header; a | after two
backslashes in a row, while one backslash, \\|, writes a | in a cell; and a
line right after a row that is not blank, a heading, or a row that starts and
ends with |. The text of an image, which is not read as words, is searched for
these as well. A heading written with #s ends at the end of its line, so
nothing runs out of it. Refusing unusual Markdown is by design: a packet that
passes is read as GitHub shows it. One form is read otherwise on purpose: a
packet wrapped in one code block, as when it is pasted into a chat, is read as
the Markdown inside it (see below).

Usage:
    python tools/template_check.py my_packet.md
    python tools/template_check.py my_packet.md --complete
    python tools/template_check.py my_packet.md --complete --json
    python tools/template_check.py my_order.md --template path/to/TASK_ORDER_TEMPLATE.md

Without --template, the script compares the document's first line with the
titles of the templates in this toolkit's templates/ folder and picks the
match; --template-dir names another folder of templates. When no title
matches, the error lists the known titles but does not repeat the document's.
Sections may be written as Markdown headings (## Rollback) or as labels
(Rollback: none), named exactly as the template names them, in plain words,
letter case and the spaces and tabs between words aside; a heading may close
with #s after a space, as in Markdown, so ## Rollback ## names Rollback, and
## Rollback## does not; a heading or label written otherwise, such as ##
Rollback (old) or ## **Rollback**, names no section, so the section is
missing, and --complete refuses the name (see above). Lines end only at a line
feed, a carriage return, or both, as Markdown reads them, so a separator such
as U+2028 starts no section. A packet wrapped in one code block, which closes
after its last line of text or not at all, is read as if it were not; the
block closes at the first fence that can close it, as Markdown reads it,
whatever fences come between, and a comment outside code is not text. Any
other code block, one around only the start of a packet included, is an
example: what it holds counts as content, so the section is not empty, but a
heading or label in it starts no section, and a placeholder, a tick, a choice,
or a table in it is not a decision. A code block ends only at a fence like the
one that opened it, at most three spaces in and followed by nothing but spaces
and tabs, as Markdown reads it, so a ``` line inside a ```` or ~~~ block is
part of the example, and so is a ~~~ line indented four spaces or a tab.
Likewise a heading or label more than three spaces in starts no section,
--complete refuses one with any space before it, and its name is padded only
with spaces and tabs, so one with a no-break space in it names no section. A
line four spaces or a tab in may be code, so a tick, a choice, or a table row
there is not a decision; a placeholder there still fails. Text is read as
Markdown shows it, outside `code`, left to right as Markdown reads it, a
paragraph's lines together, so a link's text may run over lines, though its
path and title may not: a link is its text, since its path and title are not
shown, so a backtick there opens no code, and an image is not read as words.
An HTML comment marker inside `code` is shown as written, so it hides nothing.

Exit codes: 0 = pass, 1 = fail (missing sections or possible secrets; with
--complete, also empty, undecided, unlisted, unticked, or placeholder
sections, and text not read for certain), 2 = input or template problem.
"""
from __future__ import annotations

import argparse
import json
import re
import string
import sys
import unicodedata
from pathlib import Path

DEFAULT_TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"

# A heading, a label, or a fence starts at most three spaces in, as Markdown reads it: four spaces or a tab make a
# line code or part of the block above it, and a no-break space or other spacing makes it a paragraph line. Only
# spaces and tabs pad a heading's or label's name, so one with a no-break space in it names no section (see
# same_name). A heading may close with #s only after a space or a tab, as in Markdown, so ## Status ## is Status
# and ## Status### is Status###.
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
LABEL_RE = re.compile(r"^ {0,3}([A-Za-z][A-Za-z0-9 \t/&(),.'-]{0,80}?)[ \t]*:[ \t]*(.*)$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
# A task list item as GitHub shows one: at most three spaces in, -, *, or +, one to four spaces or a tab, the box, and
# a space or tab before its label. Five spaces after the marker make the item's text code, and a no-break space or no
# space at all makes the line a sentence: neither shows a box.
CHECKBOX_RE = re.compile(r"^ {0,3}[-*+](?: {1,4}|\t)\[([ xX])\][ \t]+(.*)$")
# A line four spaces or a tab in, which Markdown may read as code: never read as a tick, a choice, or a table row.
INDENTED_RE = re.compile(r"^(?: {4}| {0,3}\t)")
# Spacing other than a space or a tab, such as a no-break space.
OTHER_SPACE_RE = re.compile(r"[^\S \t]")
# Spacing other than a space or a tab, or a control character other than the tab: Markdown reads a line that holds
# only a no-break space as text, not as a blank line, and GitHub may show a control character as nothing.
SPACING_RE = re.compile("[^\\S \\t]|[" + chr(0) + "-" + chr(8) + chr(14) + "-" + chr(31) + chr(127) + "-" + chr(159) + "]")
# ASCII punctuation, which a backslash escapes, as a character class.
ESCAPED = r"[!-/:-@\[-`{-~]"
# A character of a link's path written without < >, as this tool reads one: a backslash and the punctuation mark it
# escapes, or any character but a space, a parenthesis, a backslash, or a control character, so a\ b is no path,
# since the space ends it, and neither is a\b, which --complete refuses as a ]( that starts no link (see not_plain).
PATH_CHAR = rf"(?:\\{ESCAPED}|[^\s()\\" + chr(0) + "-" + chr(31) + chr(127) + "])"
# What follows a link's text, as Markdown reads it: (path), the path in <> or, not starting with <, with no space and
# its parentheses balanced, then an optional title in "", '', or (), with spacing, and at most one line break, around
# each. A path that starts with < and has no > is no path, as in Markdown, so [a](<b) is no link. --complete refuses
# a line break anywhere in a link's path or title (see inline_text).
LINK_TAIL_RE = re.compile(
    rf"\([ \t]*\n?[ \t]*(?:<(?:[^<>\n\\]|\\{ESCAPED})*>|(?!<)(?:{PATH_CHAR}|\({PATH_CHAR}*\))*)"
    r"(?:(?:[ \t]+\n?|[ \t]*\n)[ \t]*(?:\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|\((?:[^()\\]|\\.)*\)))?[ \t]*\n?[ \t]*\)")
# A line that starts a block of its own, so text before it is another paragraph: a heading, a list item, a quote, a
# table row, or a fence.
BLOCK_START_RE = re.compile(r"^ {0,3}(?:#{1,6}(?:[ \t]|$)|[-*+](?:[ \t]|$)|\d{1,9}[.)](?:[ \t]|$)|>|\||`{3,}|~{3,})")
# A heading written with #s, which ends at the end of its line, so no paragraph runs into or out of it.
ATX_RE = re.compile(r"^ {0,3}#{1,6}(?:[ \t]|$)")
# A line that ends the paragraph above it and is a block of its own: a heading's underline, = or -, or a rule, such as
# *** or _ _ _.
BREAK_RE = re.compile(r"^ {0,3}(?:=+|-+|(?:[-*_][ \t]*){3,})[ \t]*$")
# A line of = or - alone, in a quote or a list item as well, which right under a line of text makes that text a heading.
UNDERLINE_RE = re.compile(r"^[ \t]*(?:>[ \t]*)*(?:=+|-+)[ \t]*$")
# A heading written with #s that does not start its line: after spaces or a tab, or inside a quote or a list item.
INNER_HEADING_RE = re.compile(r"^(?:[ \t]+|[ \t]*(?:(?:>|[-*+](?=[ \t])|\d{1,9}[.)](?=[ \t]))[ \t]*)+)#{1,6}(?:[ \t]|$)")
# The marks that start a quote or a list item, a number included, which are no words of the line.
MARKERS_RE = re.compile(r"^(?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t]|$)))+")
TICK_ONE_RE = re.compile(r"^\s*tick (?:exactly )?one\b", re.I)
CHOICE_LINE_RE = re.compile(r"^[^|\-*+#\s][^|]*( / [^|]+)+$")
# A table cell that offers choices: two or more short options separated by " / ", such as "Yes / No".
CHOICE_CELL_RE = re.compile(r"^[A-Za-z][\w'-]*(?: [\w'-]+){0,3}(?: / [A-Za-z][\w'-]*(?: [\w'-]+){0,3})+$")
TABLE_SEPARATOR_RE = re.compile(r"^:?-+:?$")
# Letters that show as a blank, the Hangul fillers, which are read as no letter.
BLANK_LETTERS = frozenset(chr(code) for code in (0x115F, 0x1160, 0x3164, 0xFFA0))
PLACEHOLDER_WORDS = ("TBD", "TBC", "TODO", "FIXME", "XXX")
# What a placeholder is looked for in (see spread): GAP stands for a mark GitHub may show or not, so it may part two
# words or join two letters. It is no letter or digit.
GAP = chr(0xE000)
# What a `code` span opens and closes with, in place of its backticks, where what it holds must be told from the text
# around it (see inline_text). Neither is a letter or a digit, so each may part two words or join two letters, as GAP
# may. A document that holds one of these three characters itself has it read as GAP.
CODE_MARKS = CODE_OPEN, CODE_CLOSE = chr(0xE001), chr(0xE002)
RESERVED = {ord(char): GAP for char in CODE_MARKS}
BETWEEN = f"[{GAP}{CODE_OPEN}{CODE_CLOSE}]"
# A placeholder, its letters perhaps parted by marks, found wherever it starts, so one inside another word is found
# too, and then judged by what is around it (see placeholder_in).
SPREAD_RE = re.compile("(?=(" + "|".join(f"{BETWEEN}*".join(word) for word in PLACEHOLDER_WORDS) + "))")
# A placeholder mentioned on purpose: the placeholder alone in double quotes, straight or curly, with nothing else
# inside them and no letter or digit against them outside, past any mark, in code or not, so the quotes cannot pair
# across words or table cells, "no/TBD" mentions nothing, and neither does "ok"TBD"ok", whose quotes belong to the
# words beside it, `ok` in code included. It is looked for once marks are read as GAP (see spread), so "T_B_D" and
# "T**B**D" mention nothing either. Straight quotes pair in order (see unquoted), so neither does "ok "TBD" ok".
QUOTED_RE = re.compile(rf"(?<![\w{GAP}{CODE_OPEN}{CODE_CLOSE}])({BETWEEN}*)(?:\"(?:TBD|TBC|TODO|FIXME|XXX)\"|"
                       + chr(0x201C) + "(?:TBD|TBC|TODO|FIXME|XXX)" + chr(0x201D)
                       + rf")({BETWEEN}*)(?![\w{GAP}{CODE_OPEN}{CODE_CLOSE}])")
# A web address that GitHub turns into a link, written bare: http://, https://, ftp://, or www., in ASCII letters of
# any case, up to the next space or <. GitHub shows its characters as written, so --complete refuses one that holds a
# backtick or a bracket, which this tool would read as code or a link (see inline_text).
WEB_RE = re.compile(r"(?:https?://|ftp://|www\.)[^\s<]*", re.IGNORECASE | re.ASCII)
# An emoji code, which GitHub may show as a picture rather than its words, such as :x:.
EMOJI_RE = re.compile(r"(?i):(?:[a-z0-9_-]*[a-z_][a-z0-9_-]*|\+1|-1|100|1234):")
PLACEHOLDER_TEXT = {"to be determined", "to be confirmed"}
PLACEHOLDER_ONLY = {"tbd", "tbc", "todo", "fixme", "xxx", "placeholder"}
# ASCII punctuation, which a backslash escapes, as Markdown reads it; before any other character a backslash is shown.
PUNCTUATION = frozenset(string.punctuation)
# Plain words, as a choice, a tick's label, or a table cell that takes a choice must be written, so this tool reads
# them exactly as GitHub shows them: a letter or a digit, then letters, digits, spaces, the em dash, and . , ; : ' "
# ( ) / ? ! % + = # @ -; no other character, and so no Markdown mark, code, link, or character reference.
PLAIN_RE = re.compile("[A-Za-z0-9][A-Za-z0-9 .,;:'\"()/?!%+=#@" + chr(0x2014) + "-]*")
# A name in plain words, as a heading or label that names a section, a table's header cell, or a table row's label
# must be written: plain words (see PLAIN_RE), or &.
NAME_RE = re.compile("[A-Za-z0-9][A-Za-z0-9 .,;:'\"()/?!%+=#@&" + chr(0x2014) + "-]*")
# A line that starts a list item, so it is not part of the item above it.
ITEM_START_RE = re.compile(r"^ {0,3}(?:[-*+]|\d{1,9}[.)])(?:[ \t]|$)")
# A line that starts a list item whatever is above it: -, *, or +, and words. A number, or a mark with nothing after it,
# may be part of the item above it, as Markdown reads it.
BULLET_RE = re.compile(r"^ {0,3}[-*+][ \t]+\S")
# A tick as a decision checklist must write one: at most three spaces in, -, one space, [ ], [x], or [X], spaces,
# and its label.
TICK_LINE_RE = re.compile(r" {0,3}- \[[ xX]\] +(.*?) *")
# Anything GitHub may show as a box, in any form: [, one spacing character, x, or X, and ].
BOX_RE = re.compile(r"\[[\sxX]\]")
# The same, but not where a ( follows, which makes it a link's text, [x](path), and never a box.
LOOSE_BOX_RE = re.compile(r"\[[\sxX]\](?!\()")
# A character reference, which GitHub shows as the character it names: &#66;, &#x42;, or &amp;.
ENTITY_RE = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
# A table row as this tool reads one: at most three spaces in, starting with |.
ROW_RE = re.compile(r"^ {0,3}\|")
# A table's delimiter row, the one under its header: cells of -, with a : at either end or not, between |s.
DELIMITER_RE = re.compile(r" {0,3}\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*")
# One cell of a delimiter row: one or more -, with a : at either end or not, padded only with spaces and tabs.
DELIMITER_CELL_RE = re.compile(r"[ \t]*:?-+:?[ \t]*")
# A fence or a table row inside a quote or a list item, or four spaces or a tab in, which GitHub may read as a code
# block or a table where this tool does not (see not_plain).
CONTAINED_RE = re.compile(r"^(?:[ \t]*(?:>|[-*+](?=[ \t])|\d{1,9}[.)](?=[ \t]))[ \t]*)+(`{3,}|~{3,}|\|)(.*)$"
                          r"|^(?: {4}| {0,3}\t)[ \t]*(`{3,}|~{3,}|\|)(.*)$")

# What --complete refuses, since GitHub may show it otherwise than this tool reads it (see not_plain), and how to
# write it instead.
COMMENT_PROBLEM = ("a comment not written alone on its lines; start it with <!-- at the start of a line and end it "
                   "with --> at the end of a line, with nothing else before or after it")
HTML_PROBLEM = ("HTML, a link in < >, or a < with no space after it, which GitHub may show otherwise; write \"less "
                "than\", put it in `code`, or write a link as [text](path)")
SPACING_PROBLEM = ("a space other than a plain space or a tab, such as a no-break space, or a control character, which "
                   "GitHub may show otherwise; write a plain space, or leave a blank line empty")
EMOJI_PROBLEM = "an emoji code such as :x:, which GitHub may show as a picture; write the word, or put it in `code`"
PIPE_PROBLEM = ("a | after two backslashes in a table row, which GitHub may read otherwise; write a | in a cell as \\| "
                "with one backslash")
SEPARATOR_PROBLEM = ("a table whose second row is not a delimiter row, one cell of -, such as ---, for each cell of the "
                     "header, so GitHub may not show a table; write that row so")
WIDE_ROW = ("a table row with more cells than its header, whose extra cells GitHub does not show; give it as many cells "
            "as the header")
BOX_PROBLEM = ("a box not written - [ ] label or - [x] label, at most three spaces in, which GitHub may show otherwise; "
               "write each item that way, on a line of its own")
DECISION_LABEL = ("a decision item whose label is not one of the template's, exactly as the template writes it; write "
                  "each label as the template does, and explain the decision in another section")
LOOSE_TICK = ("a ` that opens or closes no code on its line, or in its table cell; keep each `code` on one line, or "
              "escape the ` as \\`")
REFERENCE_PROBLEM = "a character reference such as &#66;, which shows as another character; write the character"
NESTED_LINK = "a link inside a link's text, which GitHub shows otherwise; write one link"
NOT_A_LINK = ("a ]( that this tool does not read as a link, such as a path with parentheses inside parentheses, a "
              "backslash before a letter, or a < with no >; write the link as [text](path)")
LINK_BREAK = ("a link whose path or title runs onto the next line, which GitHub joins to the words around it; keep "
              "the whole link on one line")
LINK_BRACKET = ("a [ or a ] in a link's path or title, which may end another link or an image early; write the path with "
                "%5B and %5D, and the title without them")
WEB_PROBLEM = ("a web address written bare that holds a ` or a bracket, which GitHub shows as part of the address; "
               "write it as [text](address), or put it in `code`")
HEADING_PLACE = ("a heading that does not start its line, after spaces or inside a quote or a list item, which GitHub may "
                 "show inside the item or quote; start the heading at the start of its line")
UNDERLINE_PROBLEM = ("a line of = or - right under a line of text, which GitHub shows as a heading made of that text; "
                     "write a heading with #s, and leave a blank line before a rule")
START_PLACE = ("a section's label that does not start its line, or right after a list item or a quote, which GitHub may "
               "show as part of it; start the label at the start of its line, after a blank line")
NAME_PROBLEM = ("a heading or label that may be read as a template section's name but is not written as the "
                "template writes it, in plain words; write the section's name as the template does")
LABEL_PROBLEM = ("a table header or row label that may be read as the template's but is not written as the template "
                 "writes it, in plain words; write it as the template does")
WRAPPED_ITEM = ("a box item whose label runs onto the next line, which GitHub reads as part of the item; keep each "
                "item on one line, with a blank line, a heading, or another - item after it")
ITEM_PART = ("a line indented under a box item, or a rule, in a section with boxes, which GitHub may show inside "
             "an item or between items; write it at the left margin after a blank line, or leave it out")
DEFINITION_PROBLEM = ("a ]:, which may start a link reference definition or a footnote, not shown where it is written; "
                      "reword it")
CONTAINED_PROBLEM = ("a fence or a table row inside a quote or a list item, or four spaces or a tab in, which GitHub "
                     "may read otherwise; start it at the start of its line")
INDENTED_FENCE = "a fence that opens code but does not start its line; write it at the start of its line"
AFTER_ROW = ("a line right after a table row, which GitHub may read as another row; leave a blank line after the "
             "table, and start and end each row with |")
DELIMITER_PROBLEM = "a table whose first two rows do not start and end with |; start and end each row with |"
CHOICE_PROBLEM = ("the choice is not one line of plain words; write it alone on its line, in plain words, with a blank "
                  "line after it")
TICK_PROBLEM = ("a tick not written as - [x] label; write each item on a line of its own, as - [x] label or - [ ] "
                "label with a label in plain words, and a blank line after the list")
CELL_PROBLEM = "a value not written in plain words; write it in plain words"
TITLE_PLACE = ("a template section's name on the document's first line, which is read as its title; start the document "
               "with its title, and give the section under it")
REPEATED_SECTION = "the section is given more than once; give it once"

SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("API secret key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    (
        "secret assignment",
        re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"]?[A-Za-z0-9/+_=-]{16,}"),
    ),
]


def redact(text: str) -> str:
    """Replace anything that looks like a secret with [hidden]."""
    for _, pattern in SECRET_PATTERNS:
        text = pattern.sub("[hidden]", text)
    return text


def scrub(value):
    """Redact every string in a result before it is printed in any format."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [scrub(item) for item in value]
    if isinstance(value, dict):
        return {key: scrub(item) for key, item in value.items()}
    return value


class Fences:
    """Reads lines in order and says of each: "fence", "code" inside a fenced code block, or "text".

    A fence is three or more ` or ~, at most three spaces in (a ``` fence's
    words after it hold no `), and only a fence of the same character, at
    least as long, with nothing after it but spaces and tabs, closes the
    block, as Markdown reads it: a ``` line inside a ```` block or a ~~~
    block is code, and so is a ~~~ line four spaces or a tab in, or followed
    by a no-break space. A block never closed runs to the end.
    With wrapper, a fence before the document's first line of text wraps the
    whole document, so a packet wrapped in one code block is read as if it
    were not; a fence inside it opens a code block of the packet's own.
    """

    def __init__(self, wrapper: bool = False) -> None:
        self.open: str | None = None
        self.wrapper: str | None = None
        self.may_wrap = wrapper

    @staticmethod
    def closes(match: re.Match | None, fence: str) -> bool:
        return bool(match) and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) \
            and not match.group(2).strip(" \t")

    def read(self, line: str) -> str:
        match = FENCE_RE.match(line)
        if self.open:
            if self.closes(match, self.open):
                self.open = None
                return "fence"
            return "code"
        if self.wrapper and self.closes(match, self.wrapper):
            self.wrapper = None
            return "fence"
        if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
            if self.may_wrap:
                self.wrapper = match.group(1)
            else:
                self.open = match.group(1)
            self.may_wrap = False
            return "fence"
        if line.strip():
            self.may_wrap = False
        return "text"


def wraps(lines: list[str]) -> bool:
    """Whether a fence before the document's first line of text wraps the whole document, so it is read as if it were
    not: the fence closes after the document's last line of text, or never. It closes, as Markdown reads it, at the
    first fence that can close it, whatever fences come between, since a code block holds them as text: a ``` line
    inside a ~~~ block opens nothing. A fence that closes before the end wraps only the start, which is a code block
    like any other, so an example there, or two examples one after the other, cannot stand in for the packet."""
    for number, line in enumerate(lines):
        if not line.strip():
            continue
        match = FENCE_RE.match(line)
        if not match or (match.group(1)[0] == "`" and "`" in match.group(2)):
            return False
        for later in range(number + 1, len(lines)):
            if Fences.closes(FENCE_RE.match(lines[later]), match.group(1)):
                return not any(rest.strip() for rest in lines[later + 1:])
        return True
    return False


def wrapped(text: str) -> bool:
    """Whether a document is wrapped in one code block (see wraps), decided once, as Markdown shows it: its comments
    outside code are not text, and inside a code block nothing is a comment."""
    return wraps(strip_comments(text, wrapper=False).split("\n"))


def code_spans(line: str) -> list[tuple[int, int]]:
    """(start, end) of each `code` span on a line, its backticks included, read left to right as Markdown reads them.

    A run of backticks that no backslash escapes opens one, and the next run
    exactly as long closes it, so ``a`b`` is one span; a run with no run as
    long after it opens nothing and is shown as written, as is \\`.
    """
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


def comment_start(line: str) -> int:
    """Where the first HTML comment on a line starts, outside `code` and not after a backslash; -1 if none.

    Read left to right, as Markdown reads it, so `<!--` in code is shown as
    written, while a comment that starts before a backtick hides it.
    """
    spans = dict(code_spans(line))
    at = 0
    while at < len(line):
        if at in spans:
            at = spans[at]
        elif line.startswith("<!--", at):
            return at
        elif line[at] == "\\":
            at += 2
        else:
            at += 1
    return -1


def code_end(text: str, at: int) -> int | None:
    """Where the code span that the run of backticks at `at` opens ends: after the next run exactly as long on the same
    line; None if there is none, so the run is shown as written. Code that runs over lines is not read as code here,
    and --complete refuses it (see not_plain)."""
    ticks = re.match(r"`+", text[at:]).group(0)
    line_end = text.find("\n", at)
    close = re.compile(rf"(?<!`){ticks}(?!`)").search(text, at + len(ticks), len(text) if line_end == -1 else line_end)
    return close.end() if close else None


def link_text_end(text: str, at: int) -> tuple[int, int] | None:
    """For the [ at `at`, (where its text ends, where the link ends) when it opens a link as Markdown reads one,
    [text](path) or [text](path "title"); else None. Brackets in the text nest, a backslash escapes, and `code` in the
    text is read first, so a ] inside it closes nothing; the path is read before anything after it, so a backtick in
    it opens no code."""
    depth, i = 0, at
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == "`":
            close = code_end(text, i)
            i = close if close else i + len(re.match(r"`+", text[i:]).group(0))
            continue
        depth += {"[": 1, "]": -1}.get(text[i], 0)
        if depth == 0:
            tail = LINK_TAIL_RE.match(text, i + 1)
            return (i, tail.end()) if tail else None
        i += 1
    return None


def inline_text(text: str, found: list | None = None, at: int = 0, in_link: bool = False, mark: str = "",
                code: tuple[str, str] | None = None) -> str:
    """Text as Markdown shows it, read left to right in one pass, as Markdown reads it, for a placeholder or a choice.

    A backslash is dropped before the punctuation mark it escapes, so
    \\`TBD\\`, whose backticks are shown as written, reads as `TBD`; before
    any other character it is shown, as in Markdown, so app\\roved reads as
    written. Each `code` span, however many backticks, is a space, since what
    code holds is an example, or, with code, what it holds, between the two
    strings given, such as "" and "", as a name is read (see shown_name), or
    CODE_MARKS, as a placeholder is looked for (see spread); it closes only on
    the line it opens on (see code_end). A link is its text, since its path and title are not
    shown, and its path is read whole, a backtick in it included; an image is
    a space, since its text is not shown as words. Emphasis and strikethrough
    marks are dropped, so T**B**D reads as TBD and Com**plete** as Complete,
    but not an _ between two letters or digits, which Markdown shows, so
    Com_plete reads as written; each such mark is read as mark instead, such
    as GAP, since GitHub shows a * or ~ that opens or closes nothing as
    written, so p*TBD may show TBD as a word of its own (see spread). Each
    line break is kept, so the words after a link that runs over lines are
    read on the line where it ends.

    With found, each thing in the text that this tool does not read for
    certain as GitHub shows it is added to it, as (where, what), where
    counted from `at`: a backtick that opens or closes no code, a < with
    anything but a space after it, which may open HTML or a link in < >, an
    email address included, a character reference, an emoji code, a link in a
    link's text, a ]( that starts no link, a line break in a link's path or
    title, which GitHub reads as part of the link while the words on either
    side of it join, a bracket in a link's path or title, which this tool
    would count with the brackets of a link or an image around it, and a web
    address written bare that holds a backtick or a bracket (see WEB_RE and
    not_plain). An image's text is searched for them as well, since each may
    make the image end elsewhere than this tool reads it.
    """
    text = text.translate(RESERVED)

    def note(where: int, what: str) -> None:
        if found is not None:
            found.append((at + where, what))

    out, i = [], 0
    while i < len(text):
        char = text[i]
        if char == "\\":
            follows = text[i + 1:i + 2]
            escapes = follows in PUNCTUATION or follows == "\n"
            out.append(follows if escapes else char)
            i += 2 if escapes else 1
            continue
        if char == "`":
            close = code_end(text, i)
            ticks = re.match(r"`+", text[i:]).group(0)
            if close is None:
                note(i, LOOSE_TICK)
                out.append(ticks)
                i += len(ticks)
            else:
                out.append(code[0] + text[i + len(ticks):close - len(ticks)] + code[1] if code else " ")
                i = close
            continue
        link = link_text_end(text, i + 1) if text.startswith("![", i) else link_text_end(text, i) if char == "[" else None
        if link and "\n" in text[link[0]:link[1]]:
            note(i, LINK_BREAK)
        if link and re.search(r"[\[\]]", text[link[0] + 1:link[1]]):
            note(i, LINK_BRACKET)
        if link and char == "!":
            if found is not None:
                inline_text(text[i + 2:link[0]], found, at + i + 2, in_link)
            out.append(" " + "\n" * text.count("\n", i, link[1]))
            i = link[1]
        elif link:
            if in_link:
                note(i, NESTED_LINK)
            out.append(inline_text(text[i + 1:link[0]], found, at + i + 1, True, mark, code)
                       + "\n" * text.count("\n", link[0], link[1]))
            i = link[1]
        elif char == "_":
            run = re.match(r"_+", text[i:]).group(0)
            inside = text[i - 1:i].isalnum() and text[i + len(run):i + len(run) + 1].isalnum()
            out.append(run if inside else mark)
            i += len(run)
        else:
            web = WEB_RE.match(text, i) if char in "hHfFwW" else None
            if char == "]" and text.startswith("(", i + 1):
                note(i, NOT_A_LINK)
            elif char == "<" and text[i + 1:i + 2] not in ("", " ", "\t", "\n"):
                note(i, HTML_PROBLEM)
            elif ENTITY_RE.match(text, i):
                note(i, REFERENCE_PROBLEM)
            elif char == ":" and EMOJI_RE.match(text, i):
                note(i, EMOJI_PROBLEM)
            elif web and re.search(r"[`\[\]]", web.group(0)):
                note(i, WEB_PROBLEM)
            out.append(mark if char in "*~" else char)
            i += 1
    return "".join(out)


def shown_text(line: str) -> str:
    """A line's or a table cell's words as Markdown shows them, outside code (see inline_text)."""
    return inline_text(line)


def read_lines(lines: list[str], mark: str = "",
               code: tuple[str, str] | None = None) -> tuple[list[str], list[tuple[int, str]]]:
    """(each line's words as Markdown shows them, one for each line; (line index, what) for each thing in them that
    this tool does not read for certain, see inline_text).

    The lines of a paragraph are read together, so a link may run from one
    line to the next, as in Markdown; what follows it is read on the line
    where it ends, so every other line keeps its place. A blank line, and a
    line that starts a block of its own, such as a list item or a heading,
    start a new paragraph, so nothing runs into or out of them; a heading
    written with #s ends at the end of its line, and a heading's underline or a
    rule is read alone. A table row, a line that starts with |,
    is read alone, each cell on its own, as GitHub reads a table's cells, so no
    code runs from one cell to the next. Each emphasis or strikethrough mark is
    read as mark, and each `code` span as code says (see inline_text). An emoji code is
    looked for in the words as shown as well, so \\:x\\:, which shows :x:, is
    one too.
    """
    out: list[str] = []
    found: list[tuple[int, str]] = []
    group: list[str] = []

    def flush() -> None:
        first, joined, spots = len(out), "\n".join(group), []
        shown = inline_text(joined, spots, mark=mark, code=code).split("\n") if group else []
        out.extend(shown + [""] * (len(group) - len(shown)))
        found.extend((first + joined.count("\n", 0, where), what) for where, what in spots)
        group.clear()

    for number, line in enumerate(lines):
        if BREAK_RE.match(line):
            flush()
            group.append(line)
            flush()
            continue
        if ROW_RE.match(line):
            flush()
            spots = []
            out.append("|".join(inline_text(cell, spots, mark=mark, code=code)
                                for cell in re.split(r"(?<!\\)\|", line)))
            found.extend((number, what) for _, what in spots)
            continue
        if not line.strip() or BLOCK_START_RE.match(line):
            flush()
        group.append(line)
        if not line.strip() or ATX_RE.match(line):
            flush()
    flush()
    found += [(number, EMOJI_PROBLEM) for number, shown in enumerate(out) if EMOJI_RE.search(shown)]
    return out, found


def shown_lines(lines: list[str], mark: str = "", code: tuple[str, str] | None = None) -> list[str]:
    """Each line's words as Markdown shows them (see read_lines), one for each line, each emphasis or strikethrough
    mark read as mark, and each `code` span as code says."""
    return read_lines(lines, mark, code)[0]


def is_letter(char: str) -> bool:
    """Whether a character is a letter or a digit that GitHub shows, so not a filler, which shows as a blank."""
    return char.isalnum() and char not in BLANK_LETTERS


def says(lines: list[str]) -> list[bool]:
    """Whether each line shows a letter or a digit, in `code` as well: the marks that start a heading, a list item, or a
    quote, an item's number included, are not words, and neither are an empty link, an image, or a character GitHub
    shows as nothing, so [](), #, >, and 1. alone say nothing."""
    return [any(map(is_letter, MARKERS_RE.sub("", shown))) for shown in shown_lines(lines, code=("", ""))]


def spelled(text: str) -> str:
    """A name as written, each run of spaces and tabs in it as one space, so a no-break space is kept as written."""
    return " ".join(re.split(r"[ \t]+", text.strip(" \t")))


def shown_name(text: str) -> str:
    """A name as GitHub may show it: marks dropped, `code` read as what it holds, a link as its text, and each
    compatibility form, such as a full-width letter, as its plain letter, so St**at**us, St`at`us, St[at](memo)us, and
    Status in full-width letters are all Status."""
    return unicodedata.normalize("NFKD", inline_text(text, code=("", "")))


def without_notes(text: str) -> str:
    """Text with its notes in parentheses or brackets, one inside another included, as spaces, so every other character
    keeps its place; one never closed is kept."""
    count = 1
    while count:
        text, count = re.subn(r"\([^()]*\)|\[[^\[\]]*\]|\{[^{}]*\}", lambda note: " " * len(note.group(0)), text)
    return text


def name_keys(shown: str, written: bool = True) -> set[str]:
    """What a name, as shown (see shown_name), is compared by: its letters and digits only, letter case aside, & read as
    and; the same without its notes, one never closed included (see without_notes); and, for a name a document writes,
    the same without letters outside ASCII, so words added in another alphabet do not make it another name."""
    whole = shown.replace("&", " and ").casefold()
    bare = re.sub(r"[(\[{].*", "", without_notes(whole), flags=re.DOTALL)
    keys = {"".join(filter(is_letter, whole)), "".join(filter(is_letter, bare))}
    if written:
        keys.add("".join(char for char in bare if char.isascii() and is_letter(char)))
    return keys - {""}


def same_name(written: str, name: str) -> bool:
    """Whether a heading's or label's name, a table's header cell, or a row's label is the template's name: written in
    plain words (see NAME_RE), exactly as the template writes it, letter case and spaces and tabs between its words
    aside, so Human approval?, Status###, and Risk (old) are not. An empty name is only an empty one."""
    if not name.strip(" \t"):
        return not written.strip(" \t")
    # Plain words are ASCII, so no letter outside it, such as the Kelvin sign, is read as one in another case.
    return bool(NAME_RE.fullmatch(spelled(written))) and spelled(written).lower() == spelled(name).lower()


def looks_like(written: str, name: str) -> bool:
    """Whether a heading's name, a header cell, or a row's label may be read as the template's name: its letters and
    digits as GitHub may show them are the name's, with or without notes in parentheses or brackets, at any depth, and
    whatever marks, code, or links are among them (see name_keys), or its words are, as written or as shown (see words
    and normalize). --complete refuses one that looks like a name and is not it (see same_name), since a reader may
    take it for the name."""
    wanted = name_keys(shown_name(name), written=False)
    if not wanted:
        return False
    shown = shown_text(written)
    return bool(wanted & name_keys(shown_name(written))) or any(
        key(text) == key(name) for key in (words, normalize) for text in (written, shown))


def label_said(line: str, shown: str) -> str | None:
    """The name a reader may take a line of text to give, as shown: the words before its first colon outside `code` and
    outside notes in parentheses, a full-width colon included, so St**at**us: Blocked, **Status:** Blocked, and Status
    (draft: 2): Blocked each give one; or all of it, when it has no such colon and starts with an emphasis mark, as
    **Status** alone does, which GitHub shows much as a heading. shown is the line with its `code` between CODE_MARKS
    (see inline_text). None if it gives no name."""
    text = re.sub(f"{CODE_OPEN}([^{CODE_CLOSE}]*){CODE_CLOSE}", lambda span: span.group(1).replace(":", " "),
                  unicodedata.normalize("NFKD", shown))
    colon = without_notes(text).find(":")
    if colon != -1:
        return text[:colon]
    return text if line.lstrip(" \t").startswith(("*", "_")) else None


def section_named(name: str, field_names: dict[str, str]) -> str | None:
    """The template section a heading's or label's name names (field_names maps each section's name to its key): the
    one whose name it is (see same_name), or None."""
    return next((key for display, key in field_names.items() if same_name(name, display)), None)


def strip_comments(text: str, wrapper: bool = False) -> str:
    """Remove HTML comments outside code, keeping one output line per input line.

    A comment that is never closed runs to the end of the text. Inside a code
    block or `code` on its line, comment markers are example text and are kept;
    with wrapper, the block that wraps the document (see wrapped) is read as if
    it were not, so a comment inside it is removed.
    """
    out: list[str] = []
    fences = Fences(wrapper=wrapper)
    in_comment = False
    for line in text.split("\n"):
        if in_comment:
            end = line.find("-->")
            if end == -1:
                out.append("")
                continue
            line, in_comment = line[end + 3:], False
        elif fences.read(line) != "text":
            out.append(line)
            continue
        kept = []
        while True:
            start = comment_start(line)
            if start == -1:
                kept.append(line)
                break
            kept.append(line[:start])
            end = line.find("-->", start + 4)
            if end == -1:
                in_comment = True
                break
            line = line[end + 3:]
        out.append("".join(kept))
    return "\n".join(out)


def comment_problems(raw_lines: list[str], wrapper: bool = False) -> list[tuple[int, str]]:
    """(line index, what) for each comment outside code, read as strip_comments reads it, that is not alone on its
    lines. GitHub reads a comment that starts a line as HTML up to the end of the line where the first --> is, so text
    before or after it on its lines, a comment that closes as it opens, <!--> or <!--->, and a --!>, which a browser
    reads as the end of a comment as well, may each be shown otherwise than this tool reads it."""
    found: list[tuple[int, str]] = []
    fences = Fences(wrapper=wrapper)
    in_comment = False
    for number, line in enumerate(raw_lines):
        if in_comment:
            end = line.find("-->")
            if end == -1:
                if "--!>" in line:
                    found.append((number, COMMENT_PROBLEM))
                continue
            if "--!>" in line[:end] or line[end + 3:].strip(" \t"):
                found.append((number, COMMENT_PROBLEM))
            line, in_comment = line[end + 3:], False
        elif fences.read(line) != "text":
            continue
        while True:
            start = comment_start(line)
            if start == -1:
                break
            end = line.find("-->", start + 4)
            if line[:start] or line.find("-->", start + 2) != end or "--!>" in line[start:len(line) if end == -1 else end]:
                found.append((number, COMMENT_PROBLEM))
            if end == -1:
                in_comment = True
                break
            line = line[end + 3:]
            if line.strip(" \t"):
                found.append((number, COMMENT_PROBLEM))
    return found


def not_plain(raw_lines: list[str], lines: list[str], wrapper: bool = False) -> list[tuple[int, str]]:
    """(line index, what) for each thing in a document, outside code, that this tool does not read for certain as
    GitHub shows it; --complete refuses each, so that nothing GitHub shows otherwise passes (see check).

    On any line, in code as well, a space other than a space or a tab, or a
    control character; a comment not alone on its lines (see
    comment_problems); a fence that opens code but does not start its line,
    and a fence or a table row in a quote or a list item, or four spaces or a
    tab in, where GitHub may read a block that this tool does not; a ]:; a
    table whose first two rows do not start and end with |, whose second row
    is not a delimiter row with a cell for each cell of the header, or with a
    row of more cells than the header; a | after two backslashes in a row; a
    line right after a row that is not a row, a heading, or blank, which
    GitHub may read as a row; a heading that does not start its line, and a
    line of = or - right under a line of text, which GitHub shows as a heading
    made of that text; and in the text, read as Markdown reads it (see
    read_lines), a backtick that opens or closes no code on its line or in its
    cell, a < with anything but a space after it, a character reference, an
    emoji code, a link in a link's text, a bracket in a link's path or title,
    and a ]( that starts no link.
    """
    found = comment_problems(raw_lines, wrapper)
    # On every line, in code as well, since a line that holds only a no-break space is text, not a blank line, to
    # Markdown, and joins the lines around it, and a fence followed by one closes nothing.
    found += [(number, SPACING_PROBLEM) for number, line in enumerate(raw_lines) if SPACING_RE.search(line)]
    fences = Fences(wrapper=wrapper)
    text: list[str] = []
    after_row = full_row = full_header = False
    header: list[str] | None = None
    for number, line in enumerate(lines):
        before = fences.open
        kind = fences.read(line)
        if kind == "fence" and before is None and fences.open is not None and not line.startswith(("`", "~")):
            found.append((number, INDENTED_FENCE))
        text.append(line if kind == "text" else "")
        if kind != "text":
            after_row = full_row = False
            header = None
            continue
        contained = CONTAINED_RE.match(line)
        if contained:
            mark, rest = (contained.group(1), contained.group(2)) if contained.group(1) else contained.group(3, 4)
            if not (mark[0] == "`" and "`" in rest):
                found.append((number, CONTAINED_PROBLEM))
        # A heading is one that starts its line, written with #s, so each heading GitHub shows is read as one.
        if INNER_HEADING_RE.match(line):
            found.append((number, HEADING_PLACE))
        above = text[number - 1] if number else ""
        if UNDERLINE_RE.match(line) and above.strip() and not ATX_RE.match(above):
            found.append((number, UNDERLINE_PROBLEM))
        if "]:" in line:
            found.append((number, DEFINITION_PROBLEM))
        stripped = line.strip()
        row = bool(ROW_RE.match(line)) and stripped.endswith("|") and len(stripped) > 1
        if after_row and stripped and not row and not HEADING_RE.match(line):
            found.append((number, AFTER_ROW))
        if "|" in line and DELIMITER_RE.fullmatch(line) and not (row and full_row):
            found.append((number, DELIMITER_PROBLEM))
        if ROW_RE.match(line) and re.search(r"(?<!\\)(?:\\\\)+\|", line):
            found.append((number, PIPE_PROBLEM))
        # A table's second row is its delimiter row, with a cell of - for each cell of the header, and no row has
        # more cells than the header, as GitHub reads a table.
        cells = row_cells(line) if row else None
        if cells is not None and after_row and header is not None and not full_header:
            if len(cells) != len(header) or not all(DELIMITER_CELL_RE.fullmatch(cell) for cell in cells):
                found.append((number, SEPARATOR_PROBLEM))
            full_header = True
        elif cells is not None and after_row and header is not None:
            if len(cells) > len(header):
                found.append((number, WIDE_ROW))
        elif cells is not None:
            header, full_header = cells, False
        else:
            header = None
        after_row, full_row = bool(ROW_RE.match(line)), row
    found += read_lines(text)[1]
    return sorted(set(found))


def row_cells(line: str) -> list[str]:
    """A table row's cells, split at each | that one backslash does not escape, without the outer |s."""
    return re.split(r"(?<!\\)\|", line.strip(" \t")[1:-1])


class Parser(argparse.ArgumentParser):
    """An argument error shows only names this tool defines, never what was typed.

    argparse puts the typed text into its error messages, and any argument could
    be a secret that does not look like one, such as an opaque value after a
    mistyped --token. So the message is rebuilt from the kind of error and the
    tool's own option names; a message of any other kind becomes a generic one.
    """

    def error(self, message: str):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: error: {self.safe_message(message)}\n")

    def safe_message(self, message: str) -> str:
        names = set(self._option_string_actions)
        for action in self._actions:
            names.update(str(n) for n in (action.dest, action.metavar) if n)

        def defined(listed: str, sep: str) -> bool:
            return all(part in names for part in listed.split(sep))

        match = re.fullmatch(r"argument (\S+): (.*)", message, re.DOTALL)
        if match and defined(match.group(1), "/"):
            return f"argument {match.group(1)}: {self.safe_detail(match.group(2), defined)}"
        match = re.fullmatch(r"the following arguments are required: (.*)", message, re.DOTALL)
        if match and defined(match.group(1), ", "):
            return message
        match = re.fullmatch(r"ambiguous option: .* could match (.*)", message, re.DOTALL)
        if match and defined(match.group(1), ", "):
            return f"ambiguous option (not shown); it could match {match.group(1)}"
        if message.startswith("unrecognized arguments"):
            return "unrecognized arguments (not shown)"
        return "invalid arguments (not shown)"

    @staticmethod
    def safe_detail(detail: str, defined) -> str:
        if re.fullmatch(r"expected (?:one|at most one|at least one|\d+) arguments?", detail):
            return detail
        match = re.match(r"invalid (\w+) value\b", detail)
        if match:
            return f"invalid {match.group(1)} value (not shown)"
        if detail.startswith("invalid choice"):
            return "invalid choice (not shown)"
        if detail.startswith("ignored explicit argument"):
            return "takes no value (not shown)"
        match = re.fullmatch(r"not allowed with argument (\S+)", detail)
        if match and defined(match.group(1), "/"):
            return detail
        return "invalid value (not shown)"


def normalize(text: str) -> str:
    """Lowercase, drop parenthetical notes and punctuation, collapse spaces."""
    text = re.sub(r"\(.*?\)", " ", text)
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def words(text: str) -> str:
    """Lowercase words only, keeping text in parentheses (unlike normalize) and letters and digits of any alphabet, so
    Risk (Low) and Risk followed by a word in another alphabet are not Risk."""
    return " ".join(re.sub(r"[\W_]+", " ", text.lower()).split())


def one_choice(text: str, allowed: list[str]) -> bool:
    """True when text is one of the choices, alone or followed by an explanation that names none of the others."""
    said = words(text)
    for choice in sorted(allowed, key=len, reverse=True):
        if said == choice:
            return True
        if said.startswith(choice + " "):
            rest = said[len(choice):]
            return not any(re.search(rf"\b{re.escape(other)}\b", rest) for other in allowed if other != choice)
    return False


def tables(lines: list[str]) -> list[tuple[list[str], list[list[str]]]]:
    """Each Markdown table in lines, as its header cells and its body rows. A \\| inside a cell is not a border. A table
    is one only when its second row is a delimiter row with a cell for each cell of the header, as GitHub reads it."""
    found: list[dict] = []
    current = None
    for line in lines:
        stripped = line.strip(" \t")
        if len(stripped) > 1 and stripped.startswith("|") and stripped.endswith("|"):
            cells = [cell.strip(" \t") for cell in re.split(r"(?<!\\)\|", stripped[1:-1])]
            if current is None:
                current = {"header": cells, "rows": [], "separated": False}
                found.append(current)
            elif not current["separated"] and not current["rows"] and len(cells) == len(current["header"]) \
                    and all(TABLE_SEPARATOR_RE.match(cell) for cell in cells):
                current["separated"] = True
            else:
                current["rows"].append(cells)
        else:
            current = None
    return [(t["header"], t["rows"]) for t in found if t["separated"]]


def cell_choices(cell: str) -> list[str] | None:
    return [normalize(part) for part in cell.split(" / ")] if CHOICE_CELL_RE.match(cell) else None


def table_rules(lines: list[str]) -> list[dict]:
    """The table cells a template section offers as choices.

    When every row of a column offers the same choices, every row of that
    column in the document must take one. If the template names several rows
    that way (a fixed form such as the audit health table), each named row must
    also still be there; a single example row (S-001, CTX-001, or a blank label)
    marks a register, which may hold any rows. Otherwise each labeled row that
    offers choices (Status, Risk) must take one of its own. The first column is
    the label. A rule keeps its table's header cells as the template writes
    them, as a document must write them (see same_header).
    """
    rules = []
    for header, rows in tables(lines):
        key = tuple(header)
        labels = [row[0] for row in rows]
        named = len(rows) > 1 and all(normalize(l) for l in labels) and len({normalize(l) for l in labels}) == len(rows)
        for column in range(1, len(header)):
            offered = [(row, cell_choices(row[column]) if column < len(row) else None) for row in rows]
            if rows and all(options for _, options in offered) and len({tuple(o) for _, o in offered}) == 1:
                rules.append({"header": key, "column": column, "row": None, "label": None,
                              "rows": labels if named else [], "choices": offered[0][1],
                              "name": header[column] or f"column {column + 1}"})
                continue
            for row, options in offered:
                if options:
                    label = normalize(row[0])
                    rules.append({"header": key, "column": column, "row": label or None, "label": row[0],
                                  "rows": [], "choices": options,
                                  "name": row[0] or header[column] or f"column {column + 1}"})
    return rules


def table_choice_problems(lines: list[str], rules: list[dict]) -> list[str]:
    """Names of the table fields whose cells are not one of the template's choices.

    Only tables that keep the template's header row, written exactly as the
    template writes it, are checked; --complete refuses a header that looks
    like the template's and is not it (see label_problems). A labeled row that
    offers choices in the template, and each row of a fixed form, must still
    be there, exactly once: two Routing rows, even with the same rating, are
    two answers to one question. A row is the template's only when its label
    is the template's, written exactly as the template writes it (see
    same_name), so Risk (actually Low) is not the Risk row, and the Risk row
    is then missing.
    """
    found = tables(lines)
    problems = []
    for rule in rules:
        rows = [row for header, body in found if same_header(header, rule) for row in body]
        if not any(same_header(header, rule) for header, _ in found):
            continue
        if rule["row"] is not None:
            rows = [row for row in rows if same_name(row[0], rule["label"])]
            if not rows:
                problems.append(f"{rule['name']} (row missing)")
                continue
            if len(rows) > 1:
                problems.append(f"{rule['name']} (row listed {len(rows)} times)")
        for label in rule["rows"]:
            times = sum(same_name(row[0], label) for row in rows)
            if times != 1:
                problems.append(f"{label} (row {'missing' if not times else f'listed {times} times'})")
        if any(not one_choice(shown_text(row[rule["column"]]) if rule["column"] < len(row) else "", rule["choices"])
               for row in rows):
            problems.append(rule["name"])
    return list(dict.fromkeys(problems))


def same_header(header: list[str], rule: dict) -> bool:
    """Whether a table's header row is the rule's table's, each cell written exactly as the template writes it (see
    same_name)."""
    return len(header) == len(rule["header"]) and all(
        same_name(cell, name) for cell, name in zip(header, rule["header"]))


def may_be_header(header: list[str], rule: dict) -> bool:
    """Whether a table's header row may be read as the rule's table's: it holds, in any order and among any others, the
    cell of the column that takes a choice and at least one more of the template's cells, each as the template writes
    it or looking like it (see same_name and looks_like)."""
    held = [bool(name.strip()) and any(same_name(cell, name) or looks_like(cell, name) for cell in header)
            for name in rule["header"]]
    return (held[rule["column"]] or not rule["header"][rule["column"]].strip()) and sum(held) > 1


def label_problems(lines: list[str], rules: list[dict]) -> list[str]:
    """Names of the table fields whose table's header, or the label of a row the template names, looks like the
    template's and is not it (see looks_like and same_name), so no word, mark, or cell in a header or a label decides
    whether its row or column is read: Fie**ld**, Val`ue`, Field (old), and Val`ue` (old) in a header, a header with a
    column added, left out, or moved (see may_be_header), and R`is`k, **Risk**, Risk?, R`is`k (old), and Risk followed
    by a word in another alphabet as a label, are each found."""
    names = []
    for header, body in tables(lines):
        for rule in rules:
            if not same_header(header, rule):
                if may_be_header(header, rule):
                    names.append(rule["name"])
                continue
            labels = [label for label in (rule["rows"] if rule["row"] is None else [rule["label"]]) if label.strip()]
            for row in body:
                label = row[0] if row else ""
                if not any(same_name(label, name) for name in labels) and any(looks_like(label, name) for name in labels):
                    names.append(rule["name"])
    return list(dict.fromkeys(names))


def fixed_value(lines: list[str]) -> bool:
    """True when a template section holds one fixed answer, such as "Blocked".

    A fixed answer is a single short line that is not a sentence, table, list,
    or set of choices. Keeping it unchanged is correct.
    """
    text = [line.strip() for line in lines if line.strip()]
    if len(text) != 1:
        return False
    line = text[0]
    return (
        " / " not in line
        and not line.startswith(("|", "-", "*", "+"))
        and not re.match(r"\d+\.", line)
        and not line.endswith((".", "?", ":"))
        and len(line.split()) <= 4
    )


class InputProblem(Exception):
    """An input the tool cannot use. The message names the argument, never the path typed for it."""


def read_text(path: Path, what: str, errors: str = "strict") -> str:
    try:
        return path.read_text(encoding="utf-8", errors=errors)
    except UnicodeDecodeError:
        raise InputProblem(f"{what} is not UTF-8 text") from None
    except OSError as error:
        raise InputProblem(f"{what} cannot be read ({error.strerror or 'unreadable'})") from None


def parse_template(path: Path, what: str = "the template") -> dict:
    """Return the template's title, its ## sections, their text, and their choices.

    A line offers choices only when it separates them with " / " (for example
    "Complete / Blocked"). Fixed text such as "Review only" is a correct
    value, not a set of choices. A section's own text (guidance, an empty
    table) is kept so that a document still showing only that text counts as
    unchanged. A section whose text says "Tick one." is a single decision; its
    checklist items are kept as the allowed answers. A section whose text
    starts with a line of choices takes one of them; the choices are kept. So
    are the choices its tables offer in cells, such as "Yes / No".
    """
    title = None
    fields: list[tuple[str, str]] = []
    hints: dict[str, set[str]] = {}
    bodies: dict[str, str] = {}
    one_of: dict[str, set[str]] = {}
    answers: dict[str, set[str]] = {}
    choices: dict[str, list[str]] = {}
    cells: dict[str, list[dict]] = {}
    current = None
    buffer: list[str] = []
    top: list[str] = []
    fences = Fences()

    def save_hint() -> None:
        if current is None:
            return
        if not fixed_value(buffer):
            bodies[current] = normalize(" ".join(buffer))
        for line in buffer:
            if " / " in line:
                hints.setdefault(current, set()).update(
                    normalize(part) for part in line.split(" / ") if normalize(part)
                )
        if any(TICK_ONE_RE.match(line) for line in buffer):
            boxes = [CHECKBOX_RE.match(line) for line in buffer]
            one_of[current] = {words(box.group(2)) for box in boxes if box}
            answers[current] = {spelled(shown_text(box.group(2))).lower() for box in boxes if box}
        first = next((line.strip() for line in buffer if line.strip()), "")
        if CHOICE_LINE_RE.match(first):
            choices[current] = [normalize(part) for part in first.split(" / ") if normalize(part)]
        rules = table_rules(buffer)
        if rules:
            cells[current] = rules

    for line in strip_comments(read_text(path, what)).split("\n"):
        if fences.read(line) != "text":
            continue
        match = HEADING_RE.match(line)
        if match:
            level, text = len(match.group(1)), match.group(2)
            if level == 1 and title is None:
                title = text
                continue
            if level == 2:
                save_hint()
                current = normalize(text)
                fields.append((text, current))
                buffer = []
                continue
        if current is not None:
            buffer.append(line)
        elif title is not None:
            top.append(line)
    save_hint()
    if table_rules(top):
        # A table between the title and the first section, such as the task contract's Lane and Risk.
        cells[""] = table_rules(top)
    return {
        "path": path,
        "title": title or path.stem,
        "fields": fields,
        "hints": hints,
        "bodies": bodies,
        "one_of": one_of,
        "answers": answers,
        "choices": choices,
        "cells": cells,
    }


def document_title(lines: list[str], wrapper: bool = False) -> str:
    fences = Fences(wrapper=wrapper)
    for line in lines:
        if fences.read(line) != "text" or not line.strip():
            continue
        match = HEADING_RE.match(line)
        return match.group(2) if match else line.strip()
    return ""


def choose_template(title: str, template_dir: Path) -> dict | None:
    wanted = normalize(title)
    best = None
    for path in sorted(template_dir.glob("*.md")):
        template = parse_template(path, "a template in --template-dir")
        name = normalize(template["title"])
        if len(template["fields"]) >= 3 and name and name in wanted:
            if best is None or len(name) > len(normalize(best["title"])):
                best = template
    return best


def read_sections(lines: list[str], field_names: dict[str, str],
                  wrapper: bool = False) -> list[tuple[int, str, str, str]]:
    """(line index, section, kind, words) for each line after the title that belongs to a template section, in order.

    A heading or label starts a section only when it names a template section,
    written exactly as the template writes it, in plain words (see
    section_named), so Human approval (example only), Human approval?, and
    **Status** name none; any other heading or label is content of the current
    section, and --complete refuses one that looks like a section's name (see
    name_problems). Its kind is "start", with a label's words after its colon
    as its words, or none for a heading. A line inside a code block is
    "code": content as written, never a heading or a label, so an example
    there cannot stand in for a section (see Fences). Any other line is
    "text". A fence is not listed.
    """
    found: list[tuple[int, str, str, str]] = []
    current = None
    seen_title = False
    fences = Fences(wrapper=wrapper)
    for number, line in enumerate(lines):
        kind = fences.read(line)
        if kind == "fence":
            continue
        if not seen_title:
            if line.strip():
                seen_title = True
            continue
        if kind == "code":
            if current is not None:
                found.append((number, current, "code", line))
            continue
        match = HEADING_RE.match(line)
        section = section_named(match.group(2), field_names) if match else None
        if section is not None:
            current = section
            found.append((number, current, "start", ""))
            continue
        label = LABEL_RE.match(line)
        section = section_named(label.group(1), field_names) if label else None
        if section is not None:
            current = section
            found.append((number, current, "start", label.group(2)))
            continue
        if current is not None:
            found.append((number, current, "text", line))
    return found


def name_problems(lines: list[str], field_names: dict[str, str], wrapper: bool = False) -> list[tuple[int, str]]:
    """(line index, what) for each heading or label after the title, outside code, that a reader may take for a template
    section's start and that is not one, or that GitHub may show inside a list item or a quote.

    A heading, or a line of text that gives a name as a label does (see
    label_said), fails when the name looks like a section's and is not written
    as the template writes it (see looks_like and same_name), so
    ## Human approval (example only), ## **Status**, ## St`at`us (old),
    ## Human approval?, ## Status: Blocked, St**at**us: Blocked, and
    **Human approval** alone are each found, and so is a label whose name runs from one line to the next.
    Such a line names no section (see read_sections), so it could hold a
    section's text, a tick included, under a name GitHub shows as the
    section's. A section's own label fails when it does not start its line,
    or when its paragraph starts with a list item or a quote, which it is then
    part of, as Markdown reads it; a heading that does not start its line fails
    as well (see not_plain). A list item, a quote, and a table row are content
    of their section, so a name in one starts nothing. The document's first
    line is read as its title, so one that gives a section's name, which GitHub
    shows as the section, fails too.
    """
    found: list[tuple[int, str]] = []
    paragraph: list[int] = []

    def like(said: str | None) -> bool:
        return said is not None and any(
            name_keys(shown_name(display), written=False) & name_keys(said) for display in field_names)

    def flush() -> None:
        shown = inline_text("\n".join(lines[number] for number in paragraph), code=CODE_MARKS).split("\n")
        for at, number in enumerate(paragraph):
            said = label_said(lines[number], shown[at])
            if said is not None and lines[number][:1] in (" ", "\t") and section_named(said, field_names) is not None:
                found.append((number, START_PLACE))
            elif like(said) or not at and like(label_said(lines[number], " ".join(shown))):
                found.append((number, NAME_PROBLEM))
        paragraph.clear()

    seen_title = in_item = False
    fences = Fences(wrapper=wrapper)
    for number, line in enumerate(lines):
        if fences.read(line) != "text":
            flush()
            in_item = False
            continue
        heading = HEADING_RE.match(line)
        name = heading.group(2) if heading else line
        # A heading gives a name as a label does, too, so ## Status: Blocked is held to the name before its colon.
        named = like(label_said(name, inline_text(name, code=CODE_MARKS))) or bool(heading) and any(
            looks_like(name, display) for display in field_names)
        if not seen_title:
            seen_title = bool(line.strip())
            if named:
                found.append((number, TITLE_PLACE))
            continue
        label = LABEL_RE.match(line)
        if ATX_RE.match(line) or not line.strip() or BREAK_RE.match(line):
            flush()
            in_item = False
            if heading and named and section_named(name, field_names) is None:
                found.append((number, NAME_PROBLEM))
        elif label and section_named(label.group(1), field_names) is not None:
            flush()
            if in_item or line[0] in " \t":
                found.append((number, START_PLACE))
        elif ITEM_START_RE.match(line) or line.lstrip(" \t").startswith(">"):
            flush()
            in_item = True
        elif ROW_RE.match(line):
            flush()
        else:
            paragraph.append(number)
    flush()
    return found


def section_lines(entries: list[tuple[int, str, str, str]], name: str,
                  prose_only: bool = False) -> list[tuple[int, str]]:
    """(line index, words) for each content line of a section (see read_sections): a label's words after its colon,
    when it has any, and each line after it. With prose_only, a line in a code block is a blank line, so example text
    there is never read as a placeholder, a tick, or a choice."""
    return [(number, "" if prose_only and kind == "code" else words) for number, section, kind, words in entries
            if section == name and (kind != "start" or words.strip())]


def top_lines(lines: list[str], field_names: dict[str, str], wrapper: bool = False) -> list[str]:
    """The document's lines between its title and its first template section."""
    out: list[str] = []
    seen_title = False
    fences = Fences(wrapper=wrapper)
    for line in lines:
        kind = fences.read(line)
        if kind == "fence":
            continue
        if not seen_title:
            seen_title = bool(line.strip())
            continue
        if kind == "code" or INDENTED_RE.match(line):  # an example table in code is not read
            out.append("")
            continue
        heading = HEADING_RE.match(line)
        label = LABEL_RE.match(line)
        if (heading and section_named(heading.group(2), field_names) is not None) \
                or (label and section_named(label.group(1), field_names) is not None):
            break
        out.append(line)
    return out


def find_secrets(lines: list[str]) -> list[dict]:
    found = []
    for number, line in enumerate(lines, start=1):
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                found.append({"pattern": name, "line": number})
    return found


def undecided(raw_lines: list[str], choices: set[str]) -> bool:
    """True when a line still lists two or more of the template's choices, as shown, outside code (see shown_lines)."""
    for line in shown_lines(raw_lines):
        parts = [normalize(part) for part in line.split("/")]
        if sum(1 for part in parts if part in choices) >= 2:
            return True
    return False


def unticked_only(raw_lines: list[str]) -> bool:
    """True when the section is a checklist with nothing ticked and no words of explanation: a line that shows no letter
    or digit (see says), and a heading, explain nothing."""
    boxes = [CHECKBOX_RE.match(line) for line, said in zip(raw_lines, says(raw_lines))
             if CHECKBOX_RE.match(line) or said and not HEADING_RE.match(line)]
    if not boxes or not all(boxes):
        return False
    return not any(box.group(1).lower() == "x" for box in boxes)


def ticked_once(raw_lines: list[str], answers: set[str]) -> bool:
    """True when exactly one line ticks one of the template's answers.

    A ticked item that is not one of the answers, word for word, does not
    count, so ticking an unrelated line does not record a decision, and
    neither does approved (actually rejected). The same answer ticked on two
    lines counts twice. The item's label is read as shown (see inline_text),
    so a label in `code`, an example, or in an image, whose text is not shown
    as words, ticks nothing; --complete refuses any item not written - [x]
    label, with a label in plain words that is one of the template's (see
    check).
    """
    ticked = 0
    for line in raw_lines:
        box = CHECKBOX_RE.match(line)
        if box and box.group(1).lower() == "x" and words(shown_text(box.group(2))) in answers:
            ticked += 1
    return ticked == 1


def listed_choice(raw_lines: list[str], allowed: list[str]) -> bool:
    """True when the section's first line is one of the template's choices.

    An explanation may follow the choice on that line, but it must not name
    another of the choices: "Superseded by ADR-0012" passes, "Complete or
    Blocked" does not. The line is read as shown, outside code (see
    shown_lines), so `Complete` alone, an example, takes no choice, an image
    of the word takes none either, and [Complete](Blocked) takes Complete;
    --complete refuses a choice not written in plain words (see check).
    """
    first = next((number for number, line in enumerate(raw_lines) if line.strip()), None)
    return first is not None and one_choice(shown_lines(raw_lines)[first], allowed)


def unquoted(line: str) -> str:
    """A line with each placeholder mentioned in double quotes (see QUOTED_RE) as a space. Straight quotes outside `code`
    pair in order, the first with the second, so one is mentioned in them only when its first quote opens a pair."""
    def mention(found: re.Match) -> str:
        before = re.sub(f"{CODE_OPEN}[^{CODE_CLOSE}]*(?:{CODE_CLOSE}|$)", "", line[:found.end(1)])
        paired = line[found.end(1)] != '"' or before.count('"') % 2 == 0
        return f"{found.group(1)} {found.group(2)}" if paired else found.group(0)

    return QUOTED_RE.sub(mention, line)


def spread(line: str) -> str:
    """A line as shown, each emphasis or strikethrough mark read as GAP and each `code` span kept between CODE_MARKS (see
    inline_text), made ready to look for a placeholder in (see placeholder_in): each compatibility form, such as a
    full-width letter, as its plain letter, a letter and a combining mark after it taken apart, and each *, ~, or
    backslash shown as written, and each zero-width, blank, combining, or unassigned character, as GAP; then each
    placeholder mentioned on purpose (see unquoted) as a space; then each _ shown as written dropped, since an _ GitHub
    shows sits inside a word, or beside a mark or a character that parts two words, and joins the letters around it."""
    text = "".join(GAP if char in "*~\\" or char in BLANK_LETTERS or unicodedata.category(char) in {"Cf", "Mn", "Me", "Cn"}
                   else char for char in unicodedata.normalize("NFKD", line))
    return unquoted(text).replace("_", "")


def placeholder_in(line: str) -> bool:
    """Whether a line made ready by spread holds a placeholder, as GitHub may show it: its letters perhaps parted by
    marks, with no letter or digit against it on either side, and not all in one `code` span, which mentions it. A mark
    may part two words or join two letters, and so may either end of `code`, so p*TBD, T**B**D, T`B`D, and x`y`TBD each
    hold one; an _ inside a word only joins, so T_B_D holds one and my_TODO and TODO_LIST do not."""
    def apart(at: int) -> bool:
        return not 0 <= at < len(line) or not line[at].isalnum()

    def in_code(found: re.Match) -> bool:
        return line.rfind(CODE_OPEN, 0, found.start(1)) > line.rfind(CODE_CLOSE, 0, found.start(1)) \
            and CODE_CLOSE not in found.group(1)

    return any(apart(found.start(1) - 1) and apart(found.end(1)) and not in_code(found)
               for found in SPREAD_RE.finditer(line))


def only_placeholders(content: str) -> bool:
    """Whether a section's words, as normalize gives them, are placeholders and nothing else."""
    return content in PLACEHOLDER_TEXT or bool(content) and set(content.split()) <= PLACEHOLDER_ONLY


def placeholder(prose_lines: list[str], content: str) -> bool:
    """True when the section's text is only placeholders, in `code` or not, or has TBD, TODO, or similar in it.

    content is the text's words, as normalize gives them, without the marks
    and numbers that start its items; a code block is an example, and not part
    of them. Each prose line is read as shown (see
    shown_lines). A placeholder all inside one `code` span, however many backticks, that opens and closes on one
    line, and one alone in double quotes (see QUOTED_RE), are skipped, so a
    placeholder can be mentioned on purpose, and so is a link's path or title,
    which is not shown; a backtick a backslash escapes is shown as written and
    opens no code. No mark hides one: each mark GitHub may show or not, an
    emphasis mark, a *, ~, or backslash shown as written, a zero-width or
    combining character, an _ outside a word, or an end of `code`, may part
    two words or join two letters, and an _ inside a word joins two letters,
    all at once (see spread and placeholder_in), so T**B**D, T\\*\\*B\\*\\*D,
    T_B_D, T\\BD, p*TBD, plan~TBC, p*T**B**D, T`B`D, and TBD in full-width
    letters are placeholders, while my_TODO and TODO_LIST are not.
    """
    return only_placeholders(content) or any(
        placeholder_in(spread(line)) for line in shown_lines(prose_lines, GAP, CODE_MARKS))


def plain(words: str) -> bool:
    """Whether words are plain words (see PLAIN_RE), spaces at either end aside."""
    return bool(PLAIN_RE.fullmatch(words.strip(" ")))


def item_label(line: str) -> str | None:
    """An item's label as shown, letter case and the spaces between its words aside, when the line is an item written
    - [ ] label or - [x] label (see TICK_LINE_RE); else None."""
    tick = TICK_LINE_RE.fullmatch(line)
    return spelled(shown_text(tick.group(1))).lower() if tick else None


def unplain_cells(lines: list[str], rules: list[dict]) -> list[str]:
    """Names of the table fields whose cells, read for a choice (see table_choice_problems), are not plain words, as
    written: the same table and row that table_choice_problems reads."""
    names = []
    for header, body in tables(lines):
        for rule in rules:
            if not same_header(header, rule):
                continue
            for row in body:
                if rule["row"] is not None and not same_name(row[0], rule["label"]):
                    continue
                cell = row[rule["column"]] if rule["column"] < len(row) else ""
                if cell and not plain(cell):
                    names.append(rule["name"])
    return list(dict.fromkeys(names))


def check(document: Path, template_path: Path | None, template_dir: Path, complete: bool = False) -> dict:
    text = read_text(document, "the document", errors="replace")
    # Lines end only at a line feed, a carriage return, or both, as Markdown reads them; read_text has already made
    # each a line feed. Other separators, such as U+2028, end no line, so they start no section.
    raw_lines = text.split("\n")
    wrapper = wrapped(text)
    lines = strip_comments(text, wrapper).split("\n")
    title = document_title(lines, wrapper)
    if template_path is not None:
        template = parse_template(template_path, "the --template file")
    else:
        if not template_dir.is_dir():
            raise InputProblem("the --template-dir folder does not exist or is not a folder")
        template = choose_template(title, template_dir)
    if template is None:
        # The title is the document's own text, so it is not repeated here.
        known = sorted(parse_template(p, "a template in --template-dir")["title"] for p in template_dir.glob("*.md"))
        raise LookupError(
            "Could not tell which template the document follows from its title. "
            f"Pass --template. Known titles: {', '.join(known) or 'none in --template-dir'}"
        )
    # A heading or label names a section only as the template writes it (see read_sections).
    names = dict(template["fields"])
    entries = read_sections(lines, names, wrapper)
    fences = Fences(wrapper=wrapper)
    kinds = [fences.read(line) for line in lines]
    starts = {number for number, _, kind, _ in entries if kind == "start"}

    def ends(number: int) -> bool:
        """Whether a line joins no paragraph before it: it is blank, a heading, or a fence, or the end is reached."""
        return number >= len(lines) or not lines[number].strip() or bool(HEADING_RE.match(lines[number])) \
            or kinds[number] == "fence"

    def tick_written(number: int) -> bool:
        """Whether a line is a tick as a decision checklist must write one (see TICK_LINE_RE), with a label in plain
        words and no comment on it, and the line after it joins no label: it is blank, a heading, a fence, or
        another such tick, or the end is reached."""
        tick, after = TICK_LINE_RE.fullmatch(raw_lines[number]), number + 1
        return bool(tick) and raw_lines[number] == lines[number] and plain(tick.group(1)) and (
            ends(after) or raw_lines[after] == lines[after] and bool(TICK_LINE_RE.fullmatch(lines[after])))

    def item_ends(number: int) -> bool:
        """Whether the line after a box item is not part of its label: it is blank, a heading, a fence, a section's
        start, which name_problems refuses there, or an item that starts with -, *, or +, or the end is reached."""
        return ends(number) or number in starts or bool(BULLET_RE.match(lines[number]))

    unplain = [f"line {number + 1}: {what}" for number, what in not_plain(raw_lines, lines, wrapper)]
    unplain += [f"line {number + 1}: {what}" for number, what in name_problems(lines, names, wrapper)]
    missing, empty, unchanged, unlisted, unticked, not_one, placeholders = [], [], [], [], [], [], []
    for display, norm in template["fields"]:
        mine = [entry for entry in entries if entry[1] == norm]
        if not mine:
            missing.append(display)
            continue
        raw = [words for _, words in section_lines(entries, norm)]
        # Code is content, so a section holding only code is not empty, but a placeholder, a tick, a choice, or a
        # table in code is an example, not a decision: those are read from the prose lines, where code is blank. A
        # line four spaces or a tab in may be code too, so a tick, a choice, or a table row there is not read either;
        # a placeholder there still fails.
        numbered = section_lines(entries, norm, prose_only=True)
        shown = [words for _, words in numbered]
        decided = ["" if INDENTED_RE.match(line) else line for line in shown]
        # What decides the section must be written so that it is read exactly as GitHub shows it.
        if sum(kind == "start" for _, _, kind, _ in mine) > 1:
            unplain.append(f"{display}: {REPEATED_SECTION}")
        # A choice is read from the section's first line of text, which must be all of its paragraph: no line four
        # spaces or a tab in comes before it, which GitHub may join to a label above it, and the line after it ends
        # the paragraph or starts a section.
        first = next(((number, line) for (number, _), line in zip(numbered, decided) if line.strip()), None)
        written = next((number for number, line in numbered if line.strip()), None)
        if template["choices"].get(norm) and first and not (
                first[0] == written and plain(first[1]) and (ends(first[0] + 1) or first[0] + 1 in starts)):
            unplain.append(f"{display}: {CHOICE_PROBLEM}")
        if norm in template["one_of"] and any(kind != "code" and BOX_RE.search(raw_lines[number])
                                              and not tick_written(number) for number, _, kind, _ in mine):
            unplain.append(f"{display}: {TICK_PROBLEM}")
        # Each item of a decision is one of the template's, exactly as the template writes it, so no word or mark beside
        # it changes what it says: approved? is not approved.
        if norm in template["one_of"] and any(kind == "text" and item_label(raw_lines[number]) is not None
                                              and item_label(raw_lines[number]) not in template["answers"][norm]
                                              for number, _, kind, _ in mine):
            unplain.append(f"{display}: {DECISION_LABEL}")
        # Any other box is written - [ ] label or - [x] label too, on the section's label line included, where GitHub
        # shows no box, one to a line, so each box is read as GitHub shows it and nothing a reader may take for one
        # is text.
        if norm not in template["one_of"] and any(kind != "code" and LOOSE_BOX_RE.search(lines[number])
                                                  and (not TICK_LINE_RE.fullmatch(lines[number])
                                                       or len(LOOSE_BOX_RE.findall(lines[number])) > 1)
                                                  for number, _, kind, _ in mine):
            unplain.append(f"{display}: {BOX_PROBLEM}")
        # A box item's label is all on its line, so the section's boxes are each read as GitHub shows them, and a
        # label that runs onto the next line does not keep a checklist with nothing ticked from being read as one.
        if norm not in template["one_of"] and any(kind == "text" and TICK_LINE_RE.fullmatch(lines[number])
                                                  and not item_ends(number + 1) for number, _, kind, _ in mine):
            unplain.append(f"{display}: {WRAPPED_ITEM}")
        # A section with a box in it holds no line GitHub may show inside an item or between items, so what it ticks is
        # read as GitHub shows it: no line indented outside code, which may continue the item above it or start a list or
        # a quote inside it, other than a box item, and no rule.
        if any(kind != "code" and BOX_RE.search(raw_lines[number]) for number, _, kind, _ in mine) and any(
                kind == "text" and (BREAK_RE.match(lines[number]) or lines[number][:1] in (" ", "\t")
                                    and lines[number].strip() and not CHECKBOX_RE.match(lines[number]))
                for number, _, kind, _ in mine):
            unplain.append(f"{display}: {ITEM_PART}")
        unplain += [f"{display}: {name}: {CELL_PROBLEM}" for name in unplain_cells(decided, template["cells"].get(norm, []))]
        unplain += [f"{display}: {name}: {LABEL_PROBLEM}"
                    for name in label_problems(decided, template["cells"].get(norm, []))]
        content = normalize(" ".join(raw))
        # A line in a code block is content as written, and so is an image, which is shown; any other line counts only
        # for the words GitHub shows of it, so an empty link or an item with nothing but its number is no content.
        in_code = [words for number, _, kind, words in mine if kind == "code"]
        if not content or not (any(says(shown)) or "![" in " ".join(shown) or normalize(" ".join(in_code))):
            empty.append(display)
        elif placeholder(shown, normalize(" ".join(MARKERS_RE.sub("", line) for line in shown))):
            placeholders.append(display)
        elif unticked_only(decided):
            unticked.append(display)
        elif template["bodies"].get(norm) and content == template["bodies"][norm]:
            unchanged.append(display)
        elif template["hints"].get(norm) and undecided(decided, template["hints"][norm]):
            unchanged.append(display)
        elif template["choices"].get(norm) and not listed_choice(decided, template["choices"][norm]):
            unlisted.append(display)
        # A label's line is a sentence, as GitHub shows it, so a box written after the label ticks nothing.
        elif norm in template["one_of"] and not ticked_once(
                [line for (number, _), line in zip(numbered, decided) if number not in starts], template["one_of"][norm]):
            not_one.append(display)
        else:
            unlisted += [f"{display}: {name}" for name in table_choice_problems(decided, template["cells"].get(norm, []))]
    top = top_lines(lines, names, wrapper)
    unlisted += table_choice_problems(top, template["cells"].get("", []))
    unplain += [f"{name}: {CELL_PROBLEM}" for name in unplain_cells(top, template["cells"].get("", []))]
    unplain += [f"{name}: {LABEL_PROBLEM}" for name in label_problems(top, template["cells"].get("", []))]
    # Secrets are looked for in the raw text, comments included.
    secrets = find_secrets(raw_lines)
    ok = not missing and not secrets
    if complete:
        ok = ok and not (empty or unchanged or unlisted or unticked or not_one or placeholders or unplain)
    return scrub(
        {
            "document": str(document),
            "template": str(template["path"]),
            "template_title": template["title"],
            "mode": "complete" if complete else "draft",
            "expected_sections": len(template["fields"]),
            "missing": missing,
            "empty": empty,
            "unchanged_from_template": unchanged,
            "not_a_listed_choice": unlisted,
            "nothing_ticked": unticked,
            "not_exactly_one_ticked": not_one,
            "placeholders": placeholders,
            "not_plain": list(dict.fromkeys(unplain)),
            "possible_secrets": secrets,
            "ok": ok,
        }
    )


def print_report(result: dict) -> None:
    level = "FAIL" if result["mode"] == "complete" else "WARN"
    print(f"Template: {result['template_title']} ({result['template']})")
    present = result["expected_sections"] - len(result["missing"])
    print(f"Mode: {result['mode']}. Sections: {present} of {result['expected_sections']} present")
    for name in result["missing"]:
        print(f"FAIL  missing section: {name}")
    for item in result["possible_secrets"]:
        print(f"FAIL  possible secret ({item['pattern']}) on line {item['line']}; value not shown")
    for name in result["empty"]:
        print(f"{level}  empty section: {name} (write n/a if it does not apply)")
    for name in result["unchanged_from_template"]:
        print(f"{level}  unchanged from the template: {name} (replace the guidance, or keep only the choice that applies)")
    for name in result["not_a_listed_choice"]:
        print(f"{level}  not one of the template's choices: {name} (write one of them; an explanation may follow it but must not name another)")
    for name in result["nothing_ticked"]:
        print(f"{level}  nothing ticked: {name} (tick what holds, or explain in text)")
    for name in result["not_exactly_one_ticked"]:
        print(f"{level}  not exactly one decision ticked: {name} (it records a single decision; tick one of its items)")
    for name in result["placeholders"]:
        print(f"{level}  placeholder left: {name} (replace TBD or TODO with the content, or write n/a)")
    for item in result["not_plain"]:
        print(f"{level}  not read for certain as GitHub shows it: {item}")
    print("Result: " + ("PASS" if result["ok"] else "FAIL"))


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description="Check a filled-in packet or task order against its template.")
    parser.add_argument("document", type=Path, help="the filled-in packet or order")
    parser.add_argument("--template", type=Path, help="template to check against (default: detect from the title)")
    parser.add_argument(
        "--template-dir",
        type=Path,
        default=DEFAULT_TEMPLATE_DIR,
        help="folder of templates to detect from (default: this toolkit's templates/)",
    )
    parser.add_argument(
        "--complete",
        action="store_true",
        help="gate for finished work: empty, undecided, unlisted, unticked, and placeholder sections, and text not "
             "read for certain, also fail",
    )
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)
    try:
        result = check(args.document, args.template, args.template_dir, complete=args.complete)
    except (InputProblem, LookupError) as error:
        print(f"ERROR  {redact(str(error))}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"ERROR  an input cannot be read ({error.strerror or 'unreadable'})", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    # UTF-8 wherever the output goes, so a character in a file name or a quoted line cannot stop the report.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
