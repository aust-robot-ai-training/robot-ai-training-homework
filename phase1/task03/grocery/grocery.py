def main():
    count_dict={}
    while True:
        try:
            item=input().strip()
            if item=="":
                continue
            count_dict[item]=count_dict.get(item,0)+1
        except EOFError:
            break
    for k in sorted(count_dict.keys()):
        print(f"{count_dict[k]}{k}")
if __name__=="__main__":
    main()