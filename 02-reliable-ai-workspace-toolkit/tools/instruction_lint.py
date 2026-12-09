#!/usr/bin/env python3
"""Lint the agent instruction files in a repository or workspace.

Finds instruction files (AGENTS.md, CLAUDE.md, GEMINI.md, Copilot and Cursor
rule files, and similar) and runs deterministic checks:

  FAIL  a Markdown link or @import points to a file that does not exist
  FAIL  a symbolic link points to a file that does not exist
  FAIL  a line looks like a secret (the value is never printed)
  FAIL  no instruction files were found and --require was given
  WARN  the file is longer than the line budget
  WARN  a path written in backticks does not exist
  NOTE  a bare file name in backticks exists only in a subfolder (gives the path)
  WARN  a machine-specific absolute path (the value is never printed)
  WARN  a line is copied in another instruction file, or repeated in one file
  WARN  a tool-specific file sits next to AGENTS.md but does not point to it
  WARN  a TODO, TBD, FIXME, or [INSERT ...] placeholder
  NOTE  time-bound wording ("currently", "as of", a date) that may go stale

Standard library only. Read-only. No output, including error messages, shows
a value that looks like a secret: on a line that looks like one, the other
findings name the check and the line but not the text. An argument error is
rebuilt from the tool's own option names and shows nothing that was typed, and
a missing ROOT is reported without repeating the path.

Usage:
    python tools/instruction_lint.py [ROOT]
    python tools/instruction_lint.py ROOT --max-lines 150 --json
    python tools/instruction_lint.py ROOT --strict --require
    python tools/instruction_lint.py path/to/AGENTS.md

ROOT defaults to the current folder. Give a single file to lint only that file.
Use --require in a workspace that is meant to have instruction files, so that
finding none is a failure instead of a pass.

Exit codes: 0 = no failures, 1 = failures (or warnings with --strict),
2 = usage problem.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

NAMED_FILES = {
    "AGENTS.md",
    "AGENT.md",
    "CLAUDE.md",
    "CLAUDE.local.md",
    "GEMINI.md",
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
}
# Tool-specific files that should point to an AGENTS.md in the same folder.
POINTER_FILES = {"AGENT.md", "CLAUDE.md", "GEMINI.md"}
SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__", "dist", "build",
    "target", ".tox", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".next", "site-packages",
}
KNOWN_EXTENSIONS = {
    "md", "mdc", "txt", "rst", "json", "jsonl", "yaml", "yml", "toml", "ini", "cfg", "conf",
    "py", "js", "mjs", "cjs", "ts", "tsx", "jsx", "sh", "ps1", "bat", "cmd", "sql", "csv",
    "html", "css", "go", "rs", "java", "kt", "rb", "php", "cs", "xml", "ipynb", "lock",
}

FENCE_RE = re.compile(r"^\s*(```|~~~)")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
IMPORT_RE = re.compile(r"(?:^|(?<=\s))@([A-Za-z0-9_.\-/]+)")
CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")
LINE_REF_RE = re.compile(r":\d+(?:-\d+)?$")
MACHINE_PATH_RE = re.compile(
    r"(?i)\b[A-Z]:[\\/]+(?:Users|Documents and Settings)[\\/]+[^\\/\s`'\"]+"
    r"|(?<![\w.~])/home/[^/\s`'\"]+/"
    r"|(?<![\w.~])/Users/[^/\s`'\"]+/"
)
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME)\b|\[(?i:insert)\b")
TIME_RE = re.compile(
    r"(?i)\b(?:currently|as of|right now|for now|at the moment|this week|this month|temporarily)\b"
    r"|\b20\d\d-[01]\d-[0-3]\d\b"
)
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
MIN_DUPLICATE_WORDS = 6
MAX_DUPLICATES_SHOWN = 5


def find_instruction_files(root: Path) -> list[Path]:
    """Return instruction files under root, skipping dependency and build folders."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        parts = Path(dirpath).relative_to(root).parts
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if name in NAMED_FILES:
                pass
            elif parts[-1:] == (".github",) and name == "copilot-instructions.md":
                pass
            elif parts[-2:] == (".github", "instructions") and name.endswith(".instructions.md"):
                pass
            elif parts[-2:] == (".cursor", "rules") and name.endswith((".md", ".mdc")):
                pass
            else:
                continue
            if path.is_file() or path.is_symlink():
                found.append(path)
    return found


def redact(text: str) -> str:
    """Replace anything that looks like a secret with [hidden]."""
    for _, pattern in SECRET_PATTERNS:
        text = pattern.sub("[hidden]", text)
    return text


def scrub(value):
    """Redact every string in a result before it is printed as JSON."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [scrub(item) for item in value]
    if isinstance(value, dict):
        return {key: scrub(item) for key, item in value.items()}
    return value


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


def looks_secret(line: str) -> str | None:
    """Return the name of the first secret pattern the line matches."""
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(line):
            return label
    return None


def add(entry: dict, level: str, line: int | None, check: str, message: str) -> None:
    entry["findings"].append({"level": level, "line": line, "check": check, "message": redact(message)})


def outside_fences(lines: list[str]) -> list[bool]:
    """For each line, True when it is ordinary text (not inside or on a code fence)."""
    flags, in_fence = [], False
    for line in lines:
        if FENCE_RE.match(line):
            in_fence = not in_fence
            flags.append(False)
        else:
            flags.append(not in_fence)
    return flags


def path_candidate(token: str) -> tuple[str, bool] | None:
    """Return (path, always_check) when a code span looks like a relative path."""
    token = token.strip().strip("'\"")
    if not token or any(c.isspace() for c in token):
        return None
    if any(c in token for c in "*?<>{}[]|$=(),;!\\"):
        return None
    if SCHEME_RE.match(token) or token.startswith(("-", "~", "@", "#", "/")):
        return None
    token = LINE_REF_RE.sub("", token)
    last = token.rstrip("/").rsplit("/", 1)[-1]
    suffix = last.rsplit(".", 1)[-1].lower() if "." in last else ""
    if suffix in KNOWN_EXTENSIONS and not last.startswith("."):
        return token, True
    if "/" in token:
        return token, False
    return None


def path_exists(token: str, base_dir: Path, root: Path, always_check: bool) -> bool:
    clean = token.rstrip("/")
    if (base_dir / clean).exists() or (root / clean).exists():
        return True
    if not always_check:
        first = clean.split("/", 1)[0]
        if not ((base_dir / first).exists() or (root / first).exists()):
            return True  # probably not a path in this workspace (a branch or package name)
    return False


class NameIndex:
    """File names in the workspace, built on first use, to locate bare file names."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.names: dict[str, list[str]] | None = None

    def find(self, name: str) -> list[str]:
        if self.names is None:
            self.names = {}
            for dirpath, dirnames, filenames in os.walk(self.root):
                dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
                for filename in filenames:
                    rel = (Path(dirpath) / filename).relative_to(self.root).as_posix()
                    self.names.setdefault(filename.lower(), []).append(rel)
        return self.names.get(name.lower(), [])


def normalize_line(line: str) -> str:
    text = line.strip()
    text = re.sub(r"^(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|>\s*)", "", text)
    text = re.sub(r"[`*_]", "", text)
    return " ".join(text.lower().split())


def duplicate_candidate(line: str) -> str | None:
    stripped = line.strip()
    if not stripped or stripped.startswith(("#", "<!--")):
        return None
    if set(stripped) <= set("|-: "):
        return None
    text = normalize_line(stripped)
    return text if len(text.split()) >= MIN_DUPLICATE_WORDS else None


def check_text(entry: dict, path: Path, root: Path, lines: list[str], max_lines: int, names: NameIndex) -> None:
    if len(lines) > max_lines:
        add(entry, "WARN", None, "size", f"{len(lines)} lines; budget is {max_lines}. Move detail to linked documents.")
    plain = outside_fences(lines)
    seen: dict[str, int] = {}
    for number, line in enumerate(lines, start=1):
        label = looks_secret(line)
        if label:
            add(entry, "FAIL", number, "secret", f"possible secret ({label}); value not shown")

        def shown(value: str) -> str:
            # On a line that may hold a secret, never echo any of its text.
            return "(value hidden: this line may hold a secret)" if label else value

        if MACHINE_PATH_RE.search(line):
            add(entry, "WARN", number, "machine-path", "machine-specific absolute path; value not shown")
        if not plain[number - 1]:
            continue
        prose = CODE_SPAN_RE.sub(" ", line)
        for target in LINK_RE.findall(prose):
            if SCHEME_RE.match(target) or target.startswith("#"):
                continue
            clean = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not clean:
                continue
            resolved = root / clean.lstrip("/") if clean.startswith("/") else path.parent / clean
            if not resolved.exists():
                add(entry, "FAIL", number, "broken-link", f"link target not found: {shown(target)}")
        for target in IMPORT_RE.findall(prose):
            target = target.rstrip(".,;:")
            last = target.rsplit("/", 1)[-1]
            if "." not in last or last.rsplit(".", 1)[-1].lower() not in KNOWN_EXTENSIONS:
                continue
            if not (path.parent / target).exists():
                add(entry, "FAIL", number, "broken-import", f"imported file not found: {shown('@' + target)}")
        for span in CODE_SPAN_RE.findall(line):
            candidate = path_candidate(span)
            if not candidate or path_exists(candidate[0], path.parent, root, candidate[1]):
                continue
            elsewhere = names.find(candidate[0]) if "/" not in candidate[0] else []
            if elsewhere:
                places = ", ".join(elsewhere[:3]) + (" ..." if len(elsewhere) > 3 else "")
                add(entry, "NOTE", number, "bare-name",
                    f"give the path for {shown(candidate[0])}: found at {shown(places)}")
            else:
                add(entry, "WARN", number, "missing-path", f"path in backticks not found: {shown(candidate[0])}")
        if PLACEHOLDER_RE.search(line):
            add(entry, "WARN", number, "placeholder", "unfinished placeholder (TODO, TBD, FIXME, or [INSERT])")
        if TIME_RE.search(line):
            add(entry, "NOTE", number, "time-bound", "time-bound wording may go stale; link to a status document instead")
        key = duplicate_candidate(line)
        if key:
            if key in seen:
                add(entry, "WARN", number, "repeated-line", f"repeats line {seen[key]} of this file")
            else:
                seen[key] = number


def lint(root: Path, max_lines: int, only: Path | None = None) -> dict:
    files = [only] if only else find_instruction_files(root)
    results, texts = [], {}
    names = NameIndex(root)
    for path in files:
        rel = path.relative_to(root).as_posix()
        entry = {"path": rel, "lines": 0, "link_to": None, "findings": []}
        results.append(entry)
        if path.is_symlink():
            target = path.resolve()
            if not target.exists():
                add(entry, "FAIL", None, "broken-symlink", "symbolic link points to a file that does not exist")
                continue
            try:
                entry["link_to"] = target.relative_to(root.resolve()).as_posix()
            except ValueError:
                entry["link_to"] = target.name
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as error:
            add(entry, "FAIL", None, "unreadable", f"could not read the file: {error.strerror}")
            continue
        entry["lines"] = len(lines)
        texts[rel] = lines
        check_text(entry, path, root, lines, max_lines, names)

    by_path = {entry["path"]: entry for entry in results}

    # Tool-specific files should point to AGENTS.md when one sits beside them.
    for entry in results:
        path = root / entry["path"]
        if path.name not in POINTER_FILES or not (path.parent / "AGENTS.md").exists():
            continue
        if entry["link_to"] and entry["link_to"].endswith("AGENTS.md"):
            continue
        if any("AGENTS.md" in line for line in texts.get(entry["path"], [])):
            continue
        add(entry, "WARN", None, "pointer", "AGENTS.md is in the same folder, but this file does not point to it")

    # Several tool-specific files and no AGENTS.md: there is no single source.
    folders: dict[Path, list[str]] = {}
    for entry in results:
        path = root / entry["path"]
        if path.name in POINTER_FILES:
            folders.setdefault(path.parent, []).append(entry["path"])
    for folder, members in folders.items():
        if len(members) > 1 and not (folder / "AGENTS.md").exists():
            for member in members:
                add(by_path[member], "WARN", None, "no-canonical",
                    "several tool-specific files and no AGENTS.md; keep one canonical file and point to it")

    # Lines copied between instruction files.
    index: dict[str, list[tuple[str, int]]] = {}
    for rel, lines in texts.items():
        plain = outside_fences(lines)
        for number, line in enumerate(lines, start=1):
            key = duplicate_candidate(line) if plain[number - 1] else None
            if key and all(existing[0] != rel for existing in index.get(key, [])):
                index.setdefault(key, []).append((rel, number))
    grouped: dict[tuple[str, str], list[int]] = {}
    for places in index.values():
        if len(places) < 2:
            continue
        for rel, number in places:
            others = ", ".join(sorted(other for other, _ in places if other != rel))
            grouped.setdefault((rel, others), []).append(number)
    for (rel, others), numbers in sorted(grouped.items()):
        numbers.sort()
        for number in numbers[:MAX_DUPLICATES_SHOWN]:
            add(by_path[rel], "WARN", number, "copied-line", f"line also appears in {others}")
        if len(numbers) > MAX_DUPLICATES_SHOWN:
            add(by_path[rel], "WARN", None, "copied-line",
                f"{len(numbers) - MAX_DUPLICATES_SHOWN} more lines also appear in {others}")

    counts = {"FAIL": 0, "WARN": 0, "NOTE": 0}
    for entry in results:
        entry["findings"].sort(key=lambda f: (f["line"] or 0, f["level"]))
        for finding in entry["findings"]:
            counts[finding["level"]] += 1
    return {"root": str(root), "files": results, "counts": counts}


def print_report(result: dict) -> None:
    files = result["files"]
    if not files:
        root = redact(result["root"])
        if result["required_missing"]:
            print(f"FAIL  no instruction files found under {root}, and --require was given")
        else:
            print(f"No instruction files found under {root}. Use --require to make this a failure.")
    for entry in files:
        if entry["link_to"]:
            print(f"{redact(entry['path'])} -> link to {redact(entry['link_to'])}")
        else:
            unit = "line" if entry["lines"] == 1 else "lines"
            print(f"{redact(entry['path'])} ({entry['lines']} {unit})")
        for finding in entry["findings"]:
            where = f"line {finding['line']}" if finding["line"] else "file"
            print(f"  {finding['level']} {where} [{finding['check']}]: {finding['message']}")
    counts = result["counts"]
    print()
    print(f"Files: {len(files)}. Fail: {counts['FAIL']}. Warn: {counts['WARN']}. Note: {counts['NOTE']}.")
    print(f"Result: {'PASS' if result['ok'] else 'FAIL'}")


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description="Lint agent instruction files.")
    parser.add_argument("root", nargs="?", default=".", type=Path, help="folder to scan, or one file")
    parser.add_argument("--max-lines", type=int, default=200, help="line budget per file (default 200)")
    parser.add_argument("--strict", action="store_true", help="fail on warnings too")
    parser.add_argument("--require", action="store_true", help="fail when no instruction files are found")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    target = args.root
    if not target.exists():
        print("ERROR  the folder or file to scan does not exist", file=sys.stderr)
        return 2
    if target.is_file():
        result = lint(target.resolve().parent, args.max_lines, only=target.resolve())
    else:
        result = lint(target.resolve(), args.max_lines)

    counts = result["counts"]
    result["required_missing"] = args.require and not result["files"]
    if result["required_missing"]:
        counts["FAIL"] += 1
    result["ok"] = counts["FAIL"] == 0 and (not args.strict or counts["WARN"] == 0)
    if args.json:
        print(json.dumps(scrub(result), indent=2))
    else:
        print_report(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    # UTF-8 wherever the output goes, so a character in a file name or a quoted line cannot stop the report.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
