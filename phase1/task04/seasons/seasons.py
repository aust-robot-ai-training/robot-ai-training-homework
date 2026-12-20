"""Describe an age in minutes using English number words."""

from __future__ import annotations

from datetime import date
import re
import sys

import inflect


DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_birthday(value: str) -> date:
    """Parse a strict YYYY-MM-DD calendar date."""
    text = value.strip()
    if not DATE_PATTERN.fullmatch(text):
        raise ValueError("date must use YYYY-MM-DD format with two digits for month and day")
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"invalid calendar date: {text}") from exc


def minutes_between(start: date, end: date) -> int:
    """Return elapsed whole minutes between two calendar dates at midnight."""
    days = (end - start).days
    if days < 0:
        raise ValueError("date of birth cannot be in the future")
    return days * 24 * 60


def number_to_words(number: int) -> str:
    """Convert a non-negative minute count to a capitalized English phrase."""
    if number < 0:
        raise ValueError("minute count must be non-negative")
    engine = inflect.engine()
    words = engine.number_to_words(number, andword="")
    return f"{words[0].upper()}{words[1:]} minutes"


def main() -> None:
    try:
        raw = input("Date of birth: ")
        birthday = parse_birthday(raw)
        minutes = minutes_between(birthday, date.today())
        print(number_to_words(minutes))
    except (EOFError, KeyboardInterrupt):
        sys.exit("Error: no date of birth was provided")
    except ValueError as exc:
        sys.exit(f"Error: {exc}")


if __name__ == "__main__":
    main()
