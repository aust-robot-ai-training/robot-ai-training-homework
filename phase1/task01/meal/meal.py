def convert(time):
     hours, minutes = time.split(":")
     return int(hours) + int(minutes) / 60

def main():
        t = convert(input("What time is it? "))
        if 7 <= t <= 8:
            print("breakfast time")
        elif 12 <= t <= 13:
            print("lunch time")
        elif 18 <= t <= 19:
            print("dinner time")

if __name__ == "__main__":
        main()

