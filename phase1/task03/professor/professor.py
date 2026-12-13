"""P13 Little Professor."""

import random


def get_level() -> int:
    while True:
        try:
            level = int(input("Level: "))
        except ValueError:
            continue

        if level in (1, 2, 3):
            return level


def generate_integer(level: int) -> int:
    ranges = {
        1: (0, 9),
        2: (10, 99),
        3: (100, 999),
    }
    try:
        lower, upper = ranges[level]
    except KeyError as exc:
        raise ValueError("level must be 1, 2, or 3") from exc
    return random.randint(lower, upper)


def main() -> None:
    level = get_level()
    score = 0

    for _ in range(10):
        x = generate_integer(level)
        y = generate_integer(level)
        solved = False

        for _ in range(3):
            try:
                answer = int(input(f"{x} + {y} = "))
            except ValueError:
                print("EEE")
                continue

            if answer == x + y:
                score += 1
                solved = True
                break
            print("EEE")

        if not solved:
            print(f"{x} + {y} = {x + y}")

    print(f"Score: {score}")


if __name__ == "__main__":
    main()
