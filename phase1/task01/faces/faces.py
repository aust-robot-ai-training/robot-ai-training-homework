"""Convert ASCII emoticons in a sentence to emoji."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def convert(text: str) -> str:
    """Return text with :) and :( replaced by their emoji."""
    return text.replace(":)", "\U0001F642").replace(":(", "\U0001F641")


def main() -> None:
    print(convert(input()))


if __name__ == "__main__":
    main()
