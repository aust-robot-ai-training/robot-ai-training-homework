def main():
    text = input("Input: ")
    result = remove_vowels(text)
    print(f"Output: {result}")


def remove_vowels(text):
    vowels = "AEIOUaeiou"
    result_text = ""

    for char in text:
        if char not in vowels:
            result_text += char

    return result_text


if __name__ == "__main__":
    main()