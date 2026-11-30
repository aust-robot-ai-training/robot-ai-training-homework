def main():
    a=50
    while a>0:
        print(f"Amount Due: {a}")
        c=int(input("Insert Coin"))
        if c in (25,10,5):
            a-=c
    if a<=0:
        change=abs(a)
        print(f"Change Owed: {change}")
main()
