def main():
    price = 50
    due = price   
    valid_coins = {25, 10, 5}
    while due > 0:
        print(f"Amount Due: {due}")
        coin = int(input("Insert Coin: "))
        if coin in valid_coins:
            due -= coin
    change = -due
    print(f"Change Owed: {change}")

if __name__ == "__main__":
    main()