from fractions import Fraction
def main():
    while True:
        try:
            s=input("Fraction:")
            x_str,y_str=s.split("/")
            x=int(x_str)
            y=int(y_str)
            frac=Fraction(x,y)
            if frac>1:
                continue
            pct=round(float(frac)*100)
            if pct<=1:
                print("E")
            elif pct>=99:
                print("F")
            else:
                print(f"{pct}%")
            break
        except(ValueError,ZeroDivisionError):
            continue
if __name__=="__main__":
    main()