"""P13 | 小小算术老师 (Little Professor)

先选难度，再出十道加法题；每题最多回答三次，答对得 1 分，最后输出得分。
"""

import random


def get_level() -> int:
    """反复询问，直到得到 1、2 或 3 为止。"""
    while True:
        try:
            level = int(input("Level: "))
        except ValueError:
            continue
        if level in (1, 2, 3):
            return level


def generate_integer(level: int) -> int:
    """按等级生成随机整数：1 级 0-9，2 级 10-99，3 级 100-999。"""
    if level not in (1, 2, 3):
        raise ValueError("level must be 1, 2, or 3")
    lower = 0 if level == 1 else 10 ** (level - 1)
    upper = 10 ** level - 1
    return random.randint(lower, upper)


def main() -> None:
    level = get_level()
    score = 0

    for _ in range(10):
        x = generate_integer(level)
        y = generate_integer(level)

        for _ in range(3):
            try:
                answer = int(input(f"{x} + {y} = "))
            except ValueError:
                print("EEE")
                continue
            if answer == x + y:
                score += 1
                break
            print("EEE")
        else:
            print(f"{x} + {y} = {x + y}")

    print(f"Score: {score}")


if __name__ == "__main__":
    main()
