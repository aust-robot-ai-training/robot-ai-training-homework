def lenth(str):
    if not (2<=len(str)<=6):
        return False
    if not (str[0].isalpha() and str[1].isalpha()):
        return False
    num=False
    for char in str:
        if char.isdigit():
            if num==False:
                if char=='0':
                    return False
                else:
                    num=True
        else:
            if num==True:
                return False
    return True
def main():
    r=input()
    if lenth(r):
        print("Valid")
    else:
        print("Invalid")
main()

        
                

    
   