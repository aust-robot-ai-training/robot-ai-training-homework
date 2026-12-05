def main():
    coin = 0
    a = 50
    while a > 0:
        print(f"Amount Due: {a}")
        coin = int(input("Insert Coin: "))
        if coin in [5, 10, 25]:
            a -= coin
    print(f"Change Owed: {-a}")


if __name__ == "__main__":
    main()
