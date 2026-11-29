def convert(time: str) -> float:
     hour_str, min_str = time.split(":")
     hour = int(hour_str)
     minute = int(min_str)
     total = hour + minute / 60
     return total
def main():
     t = input("What time is it? ")
     time_float = convert(t)
     if 7.0 <= time_float <= 8.0:
         print("breakfast time")
     elif 12.0 <= time_float <= 13.0:
         print("lunch time")
     elif 18.0 <= time_float <= 19.0:
         print("dinner time")
     
if __name__ == "__main__":
     main()