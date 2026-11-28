greeting = input('Greeting:')
def convert(greeting):
    g = greeting.strip().lower()
    if g.startswith("hello"):
        return 0
    elif g.startswith("h"):
        return 20
    else:
        return 100

def main():
    print(f"${convert(greeting)}")

main()

