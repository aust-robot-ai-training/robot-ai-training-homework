"""P11 | FIGlet 艺术字 (Frank, Ian and Glen's Letters)

用 pyfiglet 把一行文本渲染成艺术字。
零个额外参数时随机挑选字体；两个参数时依次为 -f/--font 与字体名称。
"""

import random
import sys

from pyfiglet import Figlet


def main() -> None:
    figlet = Figlet()
    fonts = figlet.getFonts()
    args = sys.argv[1:]

    if len(args) == 0:
        font = random.choice(fonts)
    elif len(args) == 2 and args[0] in ("-f", "--font"):
        font = args[1]
        if font not in fonts:
            sys.exit(f"Invalid font: {font}")
    else:
        sys.exit("Usage: figlet.py [-f FONT]  or  figlet.py")

    figlet.setFont(font=font)
    text = input("Text: ")
    print(figlet.renderText(text))


if __name__ == "__main__":
    main()
