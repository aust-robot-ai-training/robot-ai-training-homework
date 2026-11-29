def main():
    text=input()
    for a in "aeiouAEIOU":
        text=text.replace(a,"")
    print(f"{text}")
main()
