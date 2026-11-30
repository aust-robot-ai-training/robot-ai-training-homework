def main():
    text=input("Input")
    for a in "aeiouAEIOU":
        text=text.replace(a,"")
    print(f"Output{text}")
main()
