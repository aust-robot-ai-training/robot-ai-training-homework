def is_valid(s):
    if len(s)<2 or len(s)>6:
        return False
    if not s[0].isalpha() or not s[1].isalpha():
        return False
    number_start=False
    for c in s:
        if not c.isalpha() and not c.isdigit():
            return False
        if c.isdigit():
            if number_start==False and c=='0':
                return False
            number_start=True
        else:
            if number_start==True:
                return False
    return True
plate=input("plate:")
if is_valid(plate):
    print("Valid")
else:
    print("Invalid")