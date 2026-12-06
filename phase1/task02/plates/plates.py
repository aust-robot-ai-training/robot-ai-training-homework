def is_valid(s):
    if len(s) < 2 or len(s) > 6:
        return False
    if not s[0:2].isalpha():
        return False
    if not s.isalnum():
        return False
    digit_started = False
    for char in s:
        if char.isdigit():
            if not digit_started:
                if char == '0':
                    return False
                digit_started = True
        else:
            if digit_started:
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
