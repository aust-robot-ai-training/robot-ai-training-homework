def main():
    a=0
    b=50
    while a<b:
        d=b-a
        print(f"Amount Due:{d}")
        c=int(input("Inser Coin"))
        if c in (25,10,5):
            a=a+c
          
            x=a-b
            print("Change Owed:%d"%x)
main()
