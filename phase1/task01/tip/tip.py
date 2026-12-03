def dollars_to_float(d):
    return float(d.replace('$', ''))


def percent_to_float(p):
    return float(p.replace('%', '')) / 100


def main():
    print("How much was the meal?")
    meal = dollars_to_float(input())
    print("What percentage tip would you like to give?")
    percent = percent_to_float(input())
    print(f"Leave ${meal * percent:.2f}")


if __name__ == "__main__":
    main()    