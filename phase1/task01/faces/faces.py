def convert(text):
    text = text.replace(":(", "🙁")
    text = text.replace(":)", "🙂")
    return text


def main():
    s=input()
    print(convert(s))

    
if __name__ == "__main__":
    main()    