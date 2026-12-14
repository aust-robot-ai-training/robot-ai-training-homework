def main():
    d={}
    while True:
        try:
            item=input().strip()
            if not item:
                continue
            d[item]=d.get(item,0)+1
        except EOFError:
            break
    for k in sorted(d.keys()):
        print(f"{d[k]}{k.upper()}")
if __name__=="__main__":
    main()