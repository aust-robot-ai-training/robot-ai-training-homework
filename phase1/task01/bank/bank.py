def main():
    greeting = input("Greeting: ")
    clean = greeting.lstrip().lower()
    if clean.startswith("hello"):
        print("$0")
    elif clean.startswith("h"):
        print("$20")
    else:
        print("$100")


if __name__ == "__main__":
    main()