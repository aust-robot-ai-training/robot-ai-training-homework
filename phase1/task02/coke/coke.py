"""P05 | 可乐售货机 (Coke Machine)

一瓶可乐 50 美分，只接受 25、10、5 美分的硬币。
每轮显示尚欠金额，收齐后输出找零。
"""

PRICE = 50
VALID_COINS = (25, 10, 5)


def main() -> None:
    total = 0
    while total < PRICE:
        print(f"Amount Due: {PRICE - total}")
        coin = int(input("Insert Coin: "))
        if coin in VALID_COINS:
            total += coin
    print(f"Change Owed: {total - PRICE}")


if __name__ == "__main__":
    main()
