def main():
    plate = input("Plate: ")
    if is_valid(plate):
        print("Valid")
    else:
        print("Invalid")


def is_valid(s):
    if len(s) < 2 or len(s) > 6:
        return False

    if not (s[0].isalpha() and s[1].isalpha()):
        return False

    for char in s:
        if not char.isalnum():
            return False

    first_num_index = -1
    for i in range(len(s)):
        if s[i].isdigit():
            first_num_index = i
            break

    if first_num_index != -1:
        if s[first_num_index] == '0':
            return False
        for char in s[first_num_index:]:
            if char.isalpha():
                return False

    return True


if __name__ == "__main__":
    main()