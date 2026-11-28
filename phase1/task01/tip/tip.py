print('请输入您的餐费（$xx）与小费比例（xx%）：')
cost = input()
rate =input()
c = float(cost.strip().lstrip("$"))
r = float(rate.strip().rstrip("%")) / 100
def convert(c,r):
    float_cost = float(c)
    float_rate = float(r)
    tip = float_cost * float_rate
    return tip

def main():
    tip=convert(c,r)
    print(f'Leave${tip:.2f}')
main()
