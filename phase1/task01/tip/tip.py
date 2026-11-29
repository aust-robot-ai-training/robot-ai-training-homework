def dollars_to_float(d: str) -> float:
     clean_d = d.replace("$", "")
     return float(clean_d)
def percent_to_float(p: str) -> float:
     clean_p = p.replace("%", "")
     num = float(clean_p)
     return num / 100
def main():
     meal_str = input("How much was the meal?")
     percent_str = input("What percentage would you like to tip?")
     meal = dollars_to_float(meal_str)
     rate = percent_to_float(percent_str)
     tip = meal * rate
     print(f"Leave ${tip:.2f}")
if __name__ == "__main__":
     main()