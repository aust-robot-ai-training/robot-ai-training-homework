total=50
have=0
while have < total:
    due=total-have
    print("Amount Due:",due)
    coin=int(input("Insert Coin:"))
    if coin==25 or coin==10 or coin==5:
        have=have+coin
change=have-total
print("Change Owed:",change)