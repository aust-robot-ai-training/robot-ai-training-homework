"""P06 | 删除元音 (Just setting up my twttr)

读取一行文本，移除其中的 A、E、I、O、U（大小写都算），其余字符原样保留。
"""

VOWELS = frozenset("aeiouAEIOU")


def main() -> None:
    text = input("Input: ")
    result = "".join(ch for ch in text if ch not in VOWELS)
    print(f"Output: {result}")


if __name__ == "__main__":
    main()
