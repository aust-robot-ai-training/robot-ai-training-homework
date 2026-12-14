def main():
    count_dict={}
    while True:
        try:
            item=input().strip()
            key=item.lower()
            if key in count_dict:
                count_dict[key]+=1
            else:
                count_dict[key]=1
        except EOFError:
            break
    for k in sorted(count_dict.keys()):
        print(f"{count_dict[k]}{k.upper()}")
if __name__=="__main__":
    main()