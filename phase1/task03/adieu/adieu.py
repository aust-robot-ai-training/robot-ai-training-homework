"""P12 Adieu, Adieu."""


def format_names(names: list[str]) -> str:
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return f"{', '.join(names[:-1])}, and {names[-1]}"


def main() -> None:
    names: list[str] = []
    while True:
        try:
            name = input("Name: ").strip()
        except EOFError:
            print()
            break

        if name:
            names.append(name)

    print(f"Adieu, adieu, to {format_names(names)}")


if __name__ == "__main__":
    main()
