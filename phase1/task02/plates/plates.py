def is_valid(s: str) -> bool:
     if not (2 <= len(s) <= 6):
         return False
     if not (s[0].isalpha() and s[1].isalpha()):
         return False
     has_digit = False
     for ch in s:
         if not ch.isalnum():
             return False
         if ch.isdigit():
             if not has_digit:
                 if ch == '0':
                     return False
                 has_digit = True
         else:
             if has_digit:
                 return False
     return True
def main():
     plate = input("Plate: ")
     if is_valid(plate):
         print("Valid")
     else:
         print("Invalid")
if __name__ == "__main__":
     main()