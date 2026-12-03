def main():
    Greeting=input("Greeting: ").strip().lower()
    if Greeting.startswith("hello"):
        print("$0")
    elif Greeting.startswith("h"):
        print("$20")
    else:
        print("$100")


if __name__ == "__main__":
    main()