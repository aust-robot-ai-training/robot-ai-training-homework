def lenth(s):
    if not (2<=len(s)<=6):
        return False
    if not (s[0].isalpha() and s[1].isalpha()):
        return False
    num=False
    for char in s:
        if char.isdigit():
            if num==False:
                if char=='0':
                    return False
                else:
                    num=True
        elif char.isalpha():
            if num==True:
               return False
        else:
            return False
    return True
def main():
    r=input("Plate: ")
    if lenth(r):
        print("Valid")
    else:
        print("Invalid")
main()

        
                

    
   