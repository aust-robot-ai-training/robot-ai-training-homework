"""P15 | Seasons of Love — age in minutes, written in English words.

Usage:
    python phase1/task04/seasons/seasons.py
"""

from __future__ import annotations

import re
import sys
from datetime import date

import inflect

_engine = inflect.engine()
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_birth_date(text):
    """Parse a YYYY-MM-DD birthday; raise ValueError on invalid format/date."""
    value = (text or "").strip()
    if not _DATE_PATTERN.fullmatch(value):
        raise ValueError("日期格式应为 YYYY-MM-DD")
    year, month, day = (int(part) for part in value.split("-"))
    return date(year, month, day)


def minutes_between(birth, today=None):
    """Return whole minutes between two dates (calendar-date difference)."""
    if today is None:
        today = date.today()
    delta = today - birth
    if delta.days < 0:
        raise ValueError("生日不能晚于今天")
    return delta.days * 24 * 60


def minutes_to_words(minutes):
    """Spell minutes in English, capitalised and ending in 'minutes'."""
    words = _engine.number_to_words(int(minutes), andword="")
    return words.capitalize() + " minutes"


def main():
    try:
        text = input("Date of birth: ")
        birth = parse_birth_date(text)
        minutes = minutes_between(birth)
        print(minutes_to_words(minutes))
    except (ValueError, EOFError) as exc:
        print(f"Invalid date: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
