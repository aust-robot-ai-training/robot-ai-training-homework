"""Tell the user whether it is breakfast, lunch, or dinner time."""


def convert(time: str) -> float:
    """Convert a 24-hour time like 7:30 to decimal hours (7.5)."""
    hours, minutes = time.strip().split(":")
    return int(hours) + int(minutes) / 60


def main() -> None:
    hours = convert(input("What time is it? "))
    if 7 <= hours <= 8:
        print("breakfast time")
    elif 12 <= hours <= 13:
        print("lunch time")
    elif 18 <= hours <= 19:
        print("dinner time")


if __name__ == "__main__":
    main()
