
def main():
    names=[]
    while True:
        try:
            name=input().strip()
            names.append(name)
        except EOFError:
            break
    if len(names)==1:
        out=names[0]
    elif len(names)==2:
        out=" and ".join(names)
    else:
        out=", ".join(names[:-1])+", and"+names[-1]
    print(f"Adieu,adieu,to{out}")
if __name__=="__main__":
    main()