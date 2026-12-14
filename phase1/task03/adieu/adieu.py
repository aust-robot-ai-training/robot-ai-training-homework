import inflect
def main():
    names=[]
    while True:
        try:
            name=input().strip()
            names.append(name)
        except EOFError:
            break
    p=inflect.engine()
    joined=p.join(names)
    print(f"Adieu,adieu,to{joined}")
if __name__=="__main__":
    main()