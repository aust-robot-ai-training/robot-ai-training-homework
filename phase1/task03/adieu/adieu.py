"""P12 | 告别名单 (Adieu, Adieu)

逐行读取姓名直到 EOF，按英文习惯连接后输出告别语。
一个姓名直接列出；两个用 and；三个及以上用逗号分隔，最后一项前加 ", and "。
"""


def main() -> None:
    names: list[str] = []
    while True:
        try:
            name = input("Name: ")
        except EOFError:
            print()
            break
        name = name.strip()
        if name:
            names.append(name)

    if not names:
        return

    if len(names) == 1:
        joined = names[0]
    elif len(names) == 2:
        joined = f"{names[0]} and {names[1]}"
    else:
        joined = ", ".join(names[:-1]) + f", and {names[-1]}"

    print(f"Adieu, adieu, to {joined}")


if __name__ == "__main__":
    main()
