def main():
    s = input("Input: ")
    result = ""
    for ch in s:
        if ch not in "AEIOUaeiou":
            result += ch
    print(f"Output: {result}")


if __name__ == "__main__":
    main()
