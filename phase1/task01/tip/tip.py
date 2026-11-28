"""Compute how much to leave as a tip."""


def dollars_to_float(dollars: str) -> float:
    """Convert a string like $50.00 to 50.0."""
    return float(dollars.strip().replace("$", ""))


def percent_to_float(percent: str) -> float:
    """Convert a string like 15% to 0.15."""
    return float(percent.strip().replace("%", "")) / 100


def main() -> None:
    dollars = dollars_to_float(input("How much was the meal? "))
    percent = percent_to_float(input("What percentage would you like to tip? "))
    print(f"Leave ${dollars * percent:.2f}")


if __name__ == "__main__":
    main()
