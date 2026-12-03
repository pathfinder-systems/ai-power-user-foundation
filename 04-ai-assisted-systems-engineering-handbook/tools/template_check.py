#!/usr/bin/env python3
"""Check a filled-in packet or task order against its template.

Reports template sections that are missing, sections left empty, sections that
still list two or more of the template's choices, checklist sections with no
item ticked, and lines that look like secrets. Standard library only.
Read-only. Never prints a detected secret, including in error messages.

Two modes:

    draft (default)  only missing sections and possible secrets fail; the
                     rest are warnings, so a packet can be checked while it
                     is being written.
    --complete       the gate for finished work: empty sections, undecided
                     choices, and checklists with nothing ticked also fail.
                     Write "n/a" in a section that does not apply. Use this
                     mode in stop hooks and CI.

The check is about completeness, not correctness: a packet can pass and still
be wrong. Whether the evidence is enough stays with the named reviewer.

Usage:
    python tools/template_check.py my_packet.md
    python tools/template_check.py my_packet.md --complete
    python tools/template_check.py my_packet.md --complete --json
    python tools/template_check.py my_order.md --template path/to/TASK_ORDER_TEMPLATE.md

Without --template, the script compares the document's first line with the
titles of the templates in this toolkit's templates/ folder and picks the
match. Sections may be written as Markdown headings (## Rollback) or as labels
(Rollback: none). A packet wrapped in one code block is fine.

Exit codes: 0 = pass, 1 = fail (missing sections or possible secrets; with
--complete, also empty, undecided, or unticked sections), 2 = input or
template problem.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"

HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
LABEL_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9 /&(),.'-]{0,80}?)\s*:\s*(.*)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
CHECKBOX_RE = re.compile(r"^\s*[-*+]\s+\[([ xX])\]")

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


def normalize(text: str) -> str:
    """Lowercase, drop parenthetical notes and punctuation, collapse spaces."""
    text = re.sub(r"\(.*?\)", " ", text)
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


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


def parse_template(path: Path) -> dict:
    """Return the template's title, its ## sections, their text, and their choices.

    A line offers choices only when it separates them with " / " (for example
    "Complete / Blocked"). Fixed text such as "Review only" is a correct
    value, not a set of choices. A section's own text (guidance, an empty
    table) is kept so that a document still showing only that text counts as
    unchanged.
    """
    title = None
    fields: list[tuple[str, str]] = []
    hints: dict[str, set[str]] = {}
    bodies: dict[str, str] = {}
    current = None
    buffer: list[str] = []
    in_fence = False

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

    for line in path.read_text(encoding="utf-8").splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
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
    save_hint()
    return {"path": path, "title": title or path.stem, "fields": fields, "hints": hints, "bodies": bodies}


def document_title(lines: list[str]) -> str:
    for line in lines:
        if FENCE_RE.match(line) or not line.strip():
            continue
        match = HEADING_RE.match(line)
        return match.group(2) if match else line.strip()
    return ""


def choose_template(title: str, template_dir: Path) -> dict | None:
    wanted = normalize(title)
    best = None
    for path in sorted(template_dir.glob("*.md")):
        template = parse_template(path)
        name = normalize(template["title"])
        if len(template["fields"]) >= 3 and name and name in wanted:
            if best is None or len(name) > len(normalize(best["title"])):
                best = template
    return best


def parse_document(lines: list[str], field_names: set[str]) -> dict[str, list[str]]:
    """Map each template section found in the document to its content lines.

    A heading or label starts a section only when it names a template section;
    any other heading or label is treated as content of the current section.
    """
    sections: dict[str, list[str]] = {}
    current = None
    seen_title = False
    for line in lines:
        if FENCE_RE.match(line):
            continue
        if not seen_title:
            if line.strip():
                seen_title = True
            continue
        match = HEADING_RE.match(line)
        if match and normalize(match.group(2)) in field_names:
            current = normalize(match.group(2))
            sections.setdefault(current, [])
            continue
        label = LABEL_RE.match(line)
        if label and normalize(label.group(1)) in field_names:
            current = normalize(label.group(1))
            sections.setdefault(current, [])
            if label.group(2).strip():
                sections[current].append(label.group(2))
            continue
        if current is not None:
            sections[current].append(line)
    return sections


def find_secrets(lines: list[str]) -> list[dict]:
    found = []
    for number, line in enumerate(lines, start=1):
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                found.append({"pattern": name, "line": number})
    return found


def undecided(raw_lines: list[str], choices: set[str]) -> bool:
    """True when a line still lists two or more of the template's choices."""
    for line in raw_lines:
        parts = [normalize(part) for part in line.split("/")]
        if sum(1 for part in parts if part in choices) >= 2:
            return True
    return False


def unticked_only(raw_lines: list[str]) -> bool:
    """True when the section is a checklist with nothing ticked and no other text."""
    boxes = [CHECKBOX_RE.match(line) for line in raw_lines if line.strip()]
    if not boxes or not all(boxes):
        return False
    return not any(box.group(1).lower() == "x" for box in boxes)


def check(document: Path, template_path: Path | None, template_dir: Path, complete: bool = False) -> dict:
    lines = document.read_text(encoding="utf-8", errors="replace").splitlines()
    title = document_title(lines)
    if template_path is not None:
        template = parse_template(template_path)
    else:
        template = choose_template(title, template_dir)
    if template is None:
        known = sorted(parse_template(p)["title"] for p in template_dir.glob("*.md"))
        raise LookupError(
            f"Could not tell which template '{title}' follows. "
            f"Pass --template. Known titles: {', '.join(known)}"
        )
    names = {norm for _, norm in template["fields"]}
    sections = parse_document(lines, names)
    missing, empty, unchanged, unticked = [], [], [], []
    for display, norm in template["fields"]:
        if norm not in sections:
            missing.append(display)
            continue
        raw = sections[norm]
        content = normalize(" ".join(raw))
        if not content:
            empty.append(display)
        elif unticked_only(raw):
            unticked.append(display)
        elif template["bodies"].get(norm) and content == template["bodies"][norm]:
            unchanged.append(display)
        elif template["hints"].get(norm) and undecided(raw, template["hints"][norm]):
            unchanged.append(display)
    secrets = find_secrets(lines)
    ok = not missing and not secrets
    if complete:
        ok = ok and not empty and not unchanged and not unticked
    return {
        "document": str(document),
        "template": str(template["path"]),
        "template_title": template["title"],
        "mode": "complete" if complete else "draft",
        "expected_sections": len(template["fields"]),
        "missing": missing,
        "empty": empty,
        "unchanged_from_template": unchanged,
        "nothing_ticked": unticked,
        "possible_secrets": secrets,
        "ok": ok,
    }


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
    for name in result["nothing_ticked"]:
        print(f"{level}  nothing ticked: {name} (tick what holds, or explain in text)")
    print("Result: " + ("PASS" if result["ok"] else "FAIL"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a filled-in packet or task order against its template.")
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
        help="gate for finished work: empty, undecided, and unticked sections also fail",
    )
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)
    try:
        result = check(args.document, args.template, args.template_dir, complete=args.complete)
    except (OSError, LookupError, UnicodeDecodeError) as error:
        print(f"ERROR  {redact(str(error))}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
