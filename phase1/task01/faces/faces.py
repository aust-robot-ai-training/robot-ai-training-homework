def convert(text: str) -> str:
    result = text.replace(":)","�")
    result = result.replace(":(","�")
    return result

def main():
    txt = input()
    print(convert(txt))

if __name__ == "__main__":
    main()