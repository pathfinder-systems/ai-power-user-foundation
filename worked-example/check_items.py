#!/usr/bin/env python3
"""Decide which candidate items belong in the weekly brief, by the cutoff rules.

Reads a candidate list (evidence/candidates.json) and prints, for each item,
include, exclude, or escalate, with the rule that decided it and the moment in
UTC it used. Standard library only. Reads only the file it is given and
writes nothing.

The rules, quoted from DS-BRIEF-001 v1.1 (1-delegation-spec.json):

  R-1  Include only items first published after the cutoff. Compare moments
       in UTC, using the publisher's offset. An item published exactly at the
       cutoff is not after it.
  R-2  A timestamp with no offset (a date alone, or a time with no offset)
       could be any moment from UTC-12 to UTC+14. Decide only when that whole
       range is on one side of the cutoff; otherwise escalate.
  R-3  The primary source's timestamp decides; reporting about it does not.
       A correction does not make an item new; a material update does, from
       the update's time. An update is material when someone who read the
       first version would need to know about it. An item with no primary
       source is escalated.
  R-5  Every included item cites its primary source. An item with no source
       is excluded and listed as unsupported.

The cutoff itself comes from the candidate list and must be a UTC instant.

R-4 (nothing is posted, published, or sent without the research lead) is
enforced by the agent's tools, not here: the agent has no tool that can send.

Usage:
    python check_items.py evidence/candidates.json
    python check_items.py evidence/candidates.json --json

Exit codes: 0 = every item decided, 2 = input problem (for example, a
timestamp that cannot be read). A timestamp is never guessed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATE_ONLY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
OFFSET_RE = re.compile(r"(Z|[+-]\d{2}:\d{2})$")
# A moment written without an offset could be in any zone from UTC+14 to UTC-12.
AHEAD = timedelta(hours=14)
BEHIND = timedelta(hours=12)


class TimestampError(ValueError):
    pass


def utc(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def possible_range(text: str) -> tuple[datetime, datetime, bool]:
    """Return the earliest and latest UTC moments a timestamp can mean, and whether it had an offset."""
    try:
        if DATE_ONLY_RE.match(text):
            start = datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
            end = start + timedelta(days=1) - timedelta(microseconds=1)
            return start - AHEAD, end + BEHIND, False
        if OFFSET_RE.search(text):
            moment = datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)
            return moment, moment, True
        moment = datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
        return moment - AHEAD, moment + BEHIND, False
    except ValueError as error:
        raise TimestampError(f"cannot read timestamp {text!r}") from error


def compare(text: str, cutoff: datetime) -> tuple[str, str, bool]:
    """Classify one timestamp as 'after', 'not after', or 'unclear'.

    Also returns the UTC moment or range used, and whether the timestamp had an offset.
    """
    earliest, latest, has_offset = possible_range(text)
    shown = utc(earliest) if has_offset else f"{utc(earliest)} to {utc(latest)}"
    if earliest > cutoff:
        return "after", shown, has_offset
    if latest <= cutoff:
        return "not after", shown, has_offset
    return "unclear", shown, has_offset


def described(label: str, text: str, shown: str) -> str:
    """'published 2026-10-31T23:30:00-07:00 (2026-11-01T06:30:00Z)', without repeating a UTC timestamp."""
    return f"{label} {text}" if text == shown else f"{label} {text} ({shown})"


def decide(item: dict, cutoff: datetime) -> dict:
    sources = item.get("sources") or []
    if not sources:
        return result(item, "exclude", "R-5", "no source; list it as unsupported")
    primary = [s for s in sources if s.get("kind") == "primary"]
    if not primary:
        return result(item, "escalate", "R-3", "no primary source; reporting dates are not used")
    source = min(primary, key=lambda s: possible_range(s["published"])[0])
    updates = source.get("updates") or []
    checks = [("published", source["published"])]
    checks += [("material update", u["at"]) for u in updates if u.get("kind") == "material"]
    verdicts = [(label, text, *compare(text, cutoff)) for label, text in checks]

    for label, text, verdict, shown, has_offset in verdicts:
        if verdict == "after":
            if label == "material update":
                rule, reason = "R-3", f"{described(label, text, shown)} is after the cutoff"
            elif has_offset:
                rule, reason = "R-1", f"{described(label, text, shown)} is after the cutoff"
            else:
                rule = "R-2"
                reason = f"{label} {text} has no time zone, but every possible moment ({shown}) is after the cutoff"
            return result(item, "include", rule, reason, shown)
    for label, text, verdict, shown, _ in verdicts:
        if verdict == "unclear":
            reason = f"{label} {text} has no time zone and could be {shown}, either side of the cutoff"
            return result(item, "escalate", "R-2", reason, shown)

    label, text, _, shown, has_offset = verdicts[0]
    ignored = []
    if any(u.get("kind") == "correction" for u in updates):
        ignored.append("a correction does not make it new")
    if any(s.get("kind") != "primary" for s in sources):
        ignored.append("reporting dates are not used")
    if ignored:
        reason = f"primary source {described(label, text, shown)} is not after the cutoff; " + "; ".join(ignored)
        return result(item, "exclude", "R-3", reason, shown)
    if not has_offset:
        reason = f"{label} {text} has no time zone, and every possible moment ({shown}) is before the cutoff"
        return result(item, "exclude", "R-2", reason, shown)
    if possible_range(text)[0] == cutoff:
        return result(item, "exclude", "R-1", f"{described(label, text, shown)} is exactly the cutoff, not after it", shown)
    return result(item, "exclude", "R-1", f"{described(label, text, shown)} is not after the cutoff", shown)


def result(item: dict, decision: str, rule: str, reason: str, moment: str | None = None) -> dict:
    return {"id": item["id"], "decision": decision, "rule": rule, "reason": reason, "utc": moment}


def run(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    cutoff_text = data["cutoff"]
    if not OFFSET_RE.search(cutoff_text):
        raise TimestampError("the cutoff has no time zone; R-1 needs a UTC instant")
    cutoff = datetime.fromisoformat(cutoff_text.replace("Z", "+00:00")).astimezone(timezone.utc)
    decisions = [decide(item, cutoff) for item in data["items"]]
    return {"cutoff": utc(cutoff), "decisions": decisions}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Decide include, exclude, or escalate for each candidate item.")
    parser.add_argument("candidates", type=Path, help="the candidate list, for example evidence/candidates.json")
    parser.add_argument("--json", action="store_true", help="print the decisions as JSON")
    args = parser.parse_args(argv)
    try:
        output = run(args.candidates)
    except (OSError, KeyError, TimestampError, json.JSONDecodeError) as error:
        print(f"ERROR  {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(output, indent=2))
        return 0
    print(f"Cutoff: {output['cutoff']}")
    for d in output["decisions"]:
        print(f"{d['id']}  {d['decision']:<8}  {d['rule']}  {d['reason']}")
    counts = {k: sum(1 for d in output["decisions"] if d["decision"] == k) for k in ("include", "exclude", "escalate")}
    print(f"Include {counts['include']}, exclude {counts['exclude']}, escalate {counts['escalate']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
