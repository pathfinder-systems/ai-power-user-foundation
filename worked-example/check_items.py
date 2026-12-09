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

Timestamps are ISO 8601 in one form: a date (YYYY-MM-DD), optionally followed
by a time (THH:MM, THH:MM:SS, or THH:MM:SS with up to six digits after the
seconds, using . or ,) and then optionally an offset (Z, +05:30, or +0530)
from -12:00 to +14:00. A date alone covers its whole day. The whole text is
checked against that form before any of it is converted, and anything else is
refused, never guessed: the compact form (20261101T000000Z), a space instead
of the T, an offset with no time, an hour of 24, an offset outside -12:00 to
+14:00 or with minutes past 59, or a seventh digit after the seconds, which
would be cut off and could move a moment to the other side of the cutoff. So
is a date too near the first or last day the calendar holds for its UTC range
to be worked out, a source with no URL, because R-5 needs a link to cite, and
an item ID that appears twice, because each decision must map to one item.

Usage:
    python check_items.py evidence/candidates.json
    python check_items.py evidence/candidates.json --json

Exit codes: 0 = every item decided, 2 = input problem (for example, a
timestamp in another form, with an offset outside -12:00 to +14:00, finer
than a microsecond, or too near the calendar's limits; a cutoff without a
time zone; a source without a URL; or a repeated item ID).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

TIMESTAMP_RE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2})"
    r"(?:T(?P<clock>(?:[01]\d|2[0-3]):[0-5]\d)(?::(?P<seconds>[0-5]\d)(?:[.,](?P<fraction>\d+))?)?"
    r"(?P<offset>Z|[+-]\d{2}:?\d{2})?)?"
)
FORMAT = ("YYYY-MM-DD, optionally followed by THH:MM, THH:MM:SS, or THH:MM:SS.ffffff, and then by Z, +05:30, "
          "or +0530, with an offset from -12:00 to +14:00")
SOURCE_KINDS = {"primary", "reporting"}
# A moment written without an offset could be in any zone from UTC+14 to UTC-12.
AHEAD = timedelta(hours=14)
BEHIND = timedelta(hours=12)
TICK = timedelta(microseconds=1)


class InputError(ValueError):
    pass


class TimestampError(InputError):
    pass


def utc(moment: datetime) -> str:
    """The moment in UTC, keeping fractional seconds when there are any."""
    moment = moment.astimezone(timezone.utc)
    fraction = f".{moment.microsecond:06d}".rstrip("0") if moment.microsecond else ""
    return moment.strftime("%Y-%m-%dT%H:%M:%S") + fraction + "Z"


def parse(text: str) -> tuple[datetime, str]:
    """Read a timestamp; return the moment it names and its form: date, time, or offset.

    The whole text must have the one form this checker reads before any of it
    is converted, so nothing is guessed, cut off, or rounded.
    """
    match = TIMESTAMP_RE.fullmatch(text) if isinstance(text, str) else None
    if not match:
        raise TimestampError(f"cannot read timestamp {text!r}; write {FORMAT}")
    fraction = match["fraction"] or ""
    if len(fraction) > 6:
        raise TimestampError(f"{text!r} has more than six digits after the seconds; the limit is a microsecond")
    offset = match["offset"]
    if offset and offset != "Z":
        hours, minutes = int(offset[1:3]), int(offset[-2:])
        if minutes > 59 or (hours, minutes) > ((14, 0) if offset[0] == "+" else (12, 0)):
            raise TimestampError(f"{text!r} has the offset {offset}; an offset runs from -12:00 to +14:00, "
                                 "with minutes from 00 to 59")
    try:
        if not match["clock"]:
            return datetime.fromisoformat(match["date"]), "date"
        normal = f"{match['date']}T{match['clock']}:{match['seconds'] or '00'}.{fraction.ljust(6, '0')}"
        if offset:
            normal += "+00:00" if offset == "Z" else f"{offset[:3]}:{offset[-2:]}"
        return datetime.fromisoformat(normal), "offset" if offset else "time"
    except ValueError:
        raise TimestampError(f"cannot read timestamp {text!r}: no such date, time, or offset") from None


def possible_range(text: str) -> tuple[datetime, datetime, str]:
    """Return the earliest and latest UTC moments a timestamp can mean, and its form: offset, date, or time."""
    moment, form = parse(text)
    try:
        if form == "offset":
            moment = moment.astimezone(timezone.utc)
            return moment, moment, form
        moment = moment.replace(tzinfo=timezone.utc)
        if form == "date":
            return moment - AHEAD, moment + timedelta(days=1) - TICK + BEHIND, form
        return moment - AHEAD, moment + BEHIND, form
    except OverflowError:
        raise TimestampError(f"{text!r} is too near the first or last day the calendar holds "
                             "for its UTC range to be worked out") from None


def compare(text: str, cutoff: datetime) -> tuple[str, str, bool]:
    """Classify one timestamp as 'after', 'not after', or 'unclear'.

    Also returns the UTC moment or range used, and whether the timestamp had an
    offset. A date alone covers its whole day, so its range is shown with an
    end that is not included: "X until Y".
    """
    earliest, latest, form = possible_range(text)
    has_offset = form == "offset"
    if has_offset:
        shown = utc(earliest)
    elif form == "date":
        shown = f"{utc(earliest)} until {utc(latest + TICK)}"
    else:
        shown = f"{utc(earliest)} to {utc(latest)}"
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
    for source in sources:
        if source.get("kind") not in SOURCE_KINDS:
            raise InputError(f"{item.get('id', '?')}: a source's kind must be primary or reporting")
        if not isinstance(source.get("url"), str) or not source["url"].strip():
            raise InputError(f"{item.get('id', '?')}: a source has no URL, so it cannot be cited (R-5)")
    if not sources:
        return result(item, "exclude", "R-5", "no source; list it as unsupported")
    primary = [s for s in sources if s.get("kind") == "primary"]
    if not primary:
        return result(item, "escalate", "R-3", "no primary source; reporting dates are not used")
    source = min(primary, key=lambda s: possible_range(s.get("published"))[0])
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
    if parse(cutoff_text)[1] != "offset":
        raise TimestampError("the cutoff has no time zone; R-1 needs a UTC instant")
    cutoff = possible_range(cutoff_text)[0]
    ids = [item.get("id") for item in data["items"]]
    repeated = sorted({i for i in ids if ids.count(i) > 1}, key=str)
    if repeated:
        raise InputError(f"item IDs must be unique; repeated: {', '.join(map(str, repeated))}")
    decisions = [decide(item, cutoff) for item in data["items"]]
    return {"cutoff": utc(cutoff), "decisions": decisions}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Decide include, exclude, or escalate for each candidate item.")
    parser.add_argument("candidates", type=Path, help="the candidate list, for example evidence/candidates.json")
    parser.add_argument("--json", action="store_true", help="print the decisions as JSON")
    args = parser.parse_args(argv)
    try:
        output = run(args.candidates)
    except (OSError, KeyError, InputError, json.JSONDecodeError) as error:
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
    # UTF-8 wherever the output goes, so a character in a file name or a quoted line cannot stop the report.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
