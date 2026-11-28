def convert(cost: str, rate: str) -> float:
    c = float(cost.strip().lstrip("$"))
    r = float(rate.strip().rstrip("%")) / 100
    return c * r


def main():
    cost = input("How much was the meal? ")
    rate = input("What percentage would you like to tip? ")
    print(f"Leave ${convert(cost, rate):.2f}")


main()