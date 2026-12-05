def main():
 d = 50
 while d > 0:
    print(f'Amount Due: {d}')
    c = int(input('Insert Coin: '))
    if c in (5,10,25):
        d -= c
    else:
        continue
 print(f'Change Owed: {-d}')

main()

