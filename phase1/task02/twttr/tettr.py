def main():
    vowels = {"a", "e", "i", "o", "u", "A", "E", "I", "O", "U"}
    s = input("Input: ")
    result = ""
    for char in s:
        if char not in vowels:
            result += char
    print(f"Output: {result}")
if __name__ == "__main__":
    main()