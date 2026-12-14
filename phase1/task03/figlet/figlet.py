import sys
import random
from pyfiglet import Figlet
def main():
    fig=Figlet()
    font_list=fig.getFonts()
    if len(sys.argv)==1:
        selected_font=random.choice(font_list)
    elif len(sys.argv)==3:
        if sys.argv[1] not in ("-f","--font"):
            sys.exit("Invalid option")
        selected_font=sys.argv[2]
        if selected_font not in font_list:
            sys.exit("Font not found")
    else:
        sys.exit("Wrong number of arguments")
    fig.setFont(font=selected_font)
    text=input()
    print(fig.renderText(text))
if __name__=="__main__":
    main()
    