text = input('请输入文本：')
def convert(text: str):
    return text.replace(':)', '🙂').replace(':(','☹️')

def main():
    print(convert(text))
main()





