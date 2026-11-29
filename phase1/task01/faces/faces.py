def convert(text: str) -> str:
    text =text.replace(":)","🙂")
    text =text.replace(":(","🙁")
    return text
def main():
    user_input=input()
    converted_text=convert(user_input)
    print(converted_text)
if __name__ == "__main__":
    main()