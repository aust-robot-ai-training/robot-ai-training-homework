"""P09 Fuel Gauge."""

from fractions import Fraction


def main() -> None:
    while True:
        try:
            raw = input("Fraction: ")
            if raw.count("/") != 1:
                raise ValueError("Expected X/Y")

            numerator_text, denominator_text = raw.split("/", maxsplit=1)
            numerator = int(numerator_text)
            denominator = int(denominator_text)
            value = Fraction(numerator, denominator)

            if numerator < 0 or denominator <= 0 or numerator > denominator:
                continue

            percentage = round(value * 100)
            if percentage <= 1:
                print("E")
            elif percentage >= 99:
                print("F")
            else:
                print(f"{percentage}%")
            return
        except (ValueError, ZeroDivisionError):
            continue


if __name__ == "__main__":
    main()
