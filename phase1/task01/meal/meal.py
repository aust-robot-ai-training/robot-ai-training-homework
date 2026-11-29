def convert(time: str) -> float:
    hours, minutes = time.split(":")
    return int(hours) + int(minutes) / 60


def main():
    time_input = input("What time is it? ")
    time_float = convert(time_input)

    if 7.0 <= time_float <= 8.0:
        print("breakfast time")
    elif 12.0 <= time_float <= 13.0:
        print("lunch time")
    elif 18.0 <= time_float <= 19.0:
        print("dinner time")


if __name__ == "__main__":
    main()