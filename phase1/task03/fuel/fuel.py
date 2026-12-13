"""P09 | 油量表 (Fuel Gauge)

把表示剩余油量的分数 X/Y 转换成最接近的整数百分比。
1% 及以下显示 E，99% 及以上显示 F，其余显示整数百分比。
"""


def main() -> None:
    percent = None
    while percent is None:
        try:
            fraction = input("Fraction: ")
            left, right = fraction.split("/")
            x, y = int(left), int(right)
            if y <= 0 or x < 0 or x > y:
                continue
            percent = round(x / y * 100)
        except (ValueError, ZeroDivisionError):
            continue

    if percent <= 1:
        print("E")
    elif percent >= 99:
        print("F")
    else:
        print(f"{percent}%")


if __name__ == "__main__":
    main()
