def main():
    greeting = input("Greeting: ")
    clean_greeting = greeting.lstrip().lower()

    if clean_greeting.startswith("hello"):
        print("$0")
    elif clean_greeting.startswith("h"):
        print("$20")
    else:
        print("$100")


if __name__ == "__main__":
    main()