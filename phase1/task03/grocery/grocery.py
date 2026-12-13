"""P10 Grocery List."""

from collections import Counter


def main() -> None:
    items: Counter[str] = Counter()
    while True:
        try:
            item = input().strip()
        except EOFError:
            break

        if item:
            items[item.upper()] += 1

    for item in sorted(items):
        print(items[item], item)


if __name__ == "__main__":
    main()
