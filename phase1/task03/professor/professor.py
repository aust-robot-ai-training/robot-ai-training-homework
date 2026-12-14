import random
def get_level():
    while True:
        try:
            lv=int(input("Level:"))
            if lv in (1,2,3):
                return lv
        except ValueError:
            continue
def generate_integer(level):
    if level==1:
        return random.randint(0,9)
    elif level==2:
        return random.randint(10,99)
    elif level==3:
        return random.randint(100,999)
    else:
        raise ValueError
def main():
    level=get_level()
    score=0
    for _ in range(10):
        x=generate_integer(level)
        y=generate_integer(level)
        ans=x+y
        chance=0
        while chance<3:
            try:
                user_ans=int(input(f"{x}+{y}="))
                if user_ans==ans:
                    score+=1
                    break
                else:
                    print("EEE")
                    chance+=1
            except ValueError:
                print("EEE")
                chance+=1
        if chance==3:
            print(f"{x}+{y}={ans}")
    print(f"Score:{score}")
if __name__=="__main__":
    main()