"""P10 | 购物清单 (Grocery List)

逐行读取商品名称直到 EOF，忽略大小写合并计数，按名称字母序输出。
"""


def main() -> None:
    counts: dict[str, int] = {}
    while True:
        try:
            item = input().strip().upper()
        except EOFError:
            break
        if item:
            counts[item] = counts.get(item, 0) + 1

    for item in sorted(counts):
        print(f"{counts[item]} {item}")


if __name__ == "__main__":
    main()
