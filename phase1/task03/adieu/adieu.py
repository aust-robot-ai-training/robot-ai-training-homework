
def main():
    names=[]
    while True:
        try:
            name=input().strip()
            names.append(name)
        except EOFError:
            break
    if len(names)==1:
        joined=names[0]
    elif len(names)==2:
        joined=" and ".join(names)
    else:
        joined=", ".join(names[:-1])+", and"+names[-1]
    print(f"Adieu,adieu,to{joined}")
if __name__=="__main__":
    main()