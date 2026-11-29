def dollars_to_float(d: str) -> float:
    return float(d.replace('$', ''))
def percent_to_float(p: str) -> float:
    return float(p.replace('%', ''))/100
def main():
    dollars_input=input("Huw much was the meal?")
    percent_input=input("What percentage would you like to tip?")
    amount = dollars_to_float(dollars_input)
    tip_rate =percent_to_float(percent_input)
    tip=amount*tip_rate
    print(f"Leave ${tip:.2f}")
if __name__=="__main__":
    main()