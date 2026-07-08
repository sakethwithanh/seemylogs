"""Tolerant Python log parser.

Handles multiple common formats and folds continuation lines
(tracebacks, wrapped messages) into the preceding entry.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from typing import Optional

LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
_LEVEL_ALIASES = {"WARN": "WARNING", "FATAL": "CRITICAL", "ERR": "ERROR"}

# Shared timestamp fragment. Allows one-or-more spaces (or T) between date and
# time, so double-spaced formats parse too.
_TS = r"\d{4}-\d{2}-\d{2}[ T]+\d{2}:\d{2}:\d{2}(?:[.,]\d+)?"

# 5-column pipe: ts | LEVEL | file:line | function | message
_PIPE5 = re.compile(
    r"^(?P<ts>" + _TS + r")\s*\|\s*(?P<level>[A-Z]+)\s*\|\s*[^|]*?\s*\|\s*"
    r"(?P<logger>[^|]*?)\s*\|\s*(?P<msg>.*)$"
)

# Pipe style: 2026-07-02 14:26:52 | INFO    | services.logger | message
_PIPE = re.compile(
    r"^(?P<ts>" + _TS + r")\s*\|\s*"
    r"(?P<level>[A-Z]+)\s*\|\s*(?P<logger>[^|]*?)\s*\|\s*(?P<msg>.*)$"
)

# Bracket style: 2026-07-01 11:00:06,960 [INFO] DuracellScraper: message
_BRACKET = re.compile(
    r"^(?P<ts>" + _TS + r")\s+"
    r"\[(?P<level>[A-Z]+)\]\s+(?P<logger>[^:]+?):\s?(?P<msg>.*)$"
)

# Default logging style: 2026-07-01 11:00:06,960 - name - INFO - message
_DASH = re.compile(
    r"^(?P<ts>" + _TS + r")\s*-\s*"
    r"(?P<logger>[^-]+?)\s*-\s*(?P<level>[A-Z]+)\s*-\s*(?P<msg>.*)$"
)

# Python bare basicConfig() default (no timestamp): LEVEL:name:message
#   e.g. WARNING:root:low disk space
_LEVELFIRST = re.compile(
    r"^(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|ERR|CRITICAL|FATAL):"
    r"(?P<logger>[^:]*):(?P<msg>.*)$"
)

_PATTERNS = [_PIPE5, _PIPE, _BRACKET, _DASH, _LEVELFIRST]

# Generic fallback: any line that STARTS with a timestamp is a new entry.
# Level + logger are best-effort scanned from the remainder.
_TS_HEAD = re.compile(r"^(?P<ts>" + _TS + r")\s*(?P<rest>.*)$")
_LEVEL_TOKEN = re.compile(
    r"\b(DEBUG|INFO|WARNING|WARN|ERROR|ERR|CRITICAL|FATAL)\b"
)


@dataclass
class LogEntry:
    line_no: int          # 1-based line where entry starts
    timestamp: Optional[str]
    level: Optional[str]
    logger: Optional[str]
    message: str
    raw: str              # full raw text incl. continuation lines


def _norm_level(level: Optional[str]) -> Optional[str]:
    if not level:
        return None
    level = level.upper()
    level = _LEVEL_ALIASES.get(level, level)
    return level if level in LEVELS else level


def _match(line: str):
    for pat in _PATTERNS:
        m = pat.match(line)
        if m:
            d = m.groupdict()
            return {
                "timestamp": d.get("ts"),
                "level": _norm_level(d.get("level")),
                "logger": (d.get("logger") or "").strip() or None,
                "message": d.get("msg", ""),
            }
    # Generic fallback for drifted/unknown formats: leading timestamp = new entry.
    m = _TS_HEAD.match(line)
    if m:
        rest = m.group("rest")
        lvl = _LEVEL_TOKEN.search(rest)
        return {
            "timestamp": m.group("ts"),
            "level": _norm_level(lvl.group(1)) if lvl else None,
            "logger": None,
            "message": rest,
        }
    return None


def parse_text(text: str) -> list[LogEntry]:
    """Parse log text into structured entries; unmatched lines fold into prev."""
    entries: list[LogEntry] = []
    for i, line in enumerate(text.splitlines(), start=1):
        parsed = _match(line)
        if parsed:
            entries.append(
                LogEntry(
                    line_no=i,
                    timestamp=parsed["timestamp"],
                    level=parsed["level"],
                    logger=parsed["logger"],
                    message=parsed["message"],
                    raw=line,
                )
            )
        elif entries:
            # continuation (traceback / wrapped line) -> attach to previous
            prev = entries[-1]
            prev.message += "\n" + line
            prev.raw += "\n" + line
        else:
            # leading noise before any timestamped line
            entries.append(
                LogEntry(
                    line_no=i,
                    timestamp=None,
                    level=None,
                    logger=None,
                    message=line,
                    raw=line,
                )
            )
    return entries


def _time_bucket(ts: str) -> Optional[str]:
    # bucket by minute: 'YYYY-MM-DD HH:MM'
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[ T]+(\d{2}:\d{2})", ts)
    return f"{m.group(1)} {m.group(2)}" if m else None


def build_stats(entries: list[LogEntry]) -> dict:
    """Level counts, per-minute timeline, and error entries with tracebacks."""
    level_counts = {lvl: 0 for lvl in LEVELS}
    other_levels: dict[str, int] = {}
    timeline: dict[str, dict] = {}
    errors: list[dict] = []

    for e in entries:
        lvl = e.level
        if lvl in level_counts:
            level_counts[lvl] += 1
        elif lvl:
            other_levels[lvl] = other_levels.get(lvl, 0) + 1

        if e.timestamp:
            bucket = _time_bucket(e.timestamp)
            if bucket:
                b = timeline.setdefault(
                    bucket, {"bucket": bucket, "total": 0, "error": 0}
                )
                b["total"] += 1
                if lvl in ("ERROR", "CRITICAL"):
                    b["error"] += 1

        if lvl in ("ERROR", "CRITICAL"):
            errors.append(
                {
                    "line_no": e.line_no,
                    "timestamp": e.timestamp,
                    "level": lvl,
                    "logger": e.logger,
                    "message": e.message,
                }
            )

    return {
        "total": len(entries),
        "level_counts": level_counts,
        "other_levels": other_levels,
        "timeline": sorted(timeline.values(), key=lambda x: x["bucket"]),
        "errors": errors,
        "error_count": len(errors),
    }


def parse_file(path: str) -> dict:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    entries = parse_text(text)
    return {
        "entries": [asdict(e) for e in entries],
        "stats": build_stats(entries),
    }
