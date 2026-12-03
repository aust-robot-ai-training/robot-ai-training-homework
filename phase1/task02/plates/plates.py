"""P07 | 个性车牌 (Vanity Plates)

规则：
- 长度 2--6 个字符；
- 开头至少两个字符是字母；
- 数字若出现，必须连续位于车牌末尾，且数字部分的第一位是 1--9；
- 纯字母车牌也有效。
"""


def is_valid(s: str) -> bool:
    """判断车牌 s 是否符合规则。"""
    if not 2 <= len(s) <= 6:
        return False

    # 开头至少两个字母
    if not (s[0].isalpha() and s[1].isalpha()):
        return False

    # 找到第一个数字的位置，其后必须全是数字
    index = 0
    while index < len(s) and s[index].isalpha():
        index += 1

    digits = s[index:]
    if digits:
        if not digits.isdigit():
            return False
        if digits[0] == "0":
            return False

    return True


def main() -> None:
    plate = input("Plate: ")
    print("Valid" if is_valid(plate) else "Invalid")


if __name__ == "__main__":
    main()
