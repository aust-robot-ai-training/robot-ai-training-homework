# P07 个性车牌
# 规则：
#   1. 长度 2—6
#   2. 开头至少两个字母
#   3. 只能由字母和数字组成
#   4. 数字只能出现在末尾，且数字部分第一位不能是 0
# 运行：python phase1\task02\plates\plates.py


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
