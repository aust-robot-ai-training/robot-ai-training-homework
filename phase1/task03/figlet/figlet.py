"""P11 FIGlet art."""

import random
import sys

from pyfiglet import Figlet


def main() -> None:
    arguments = sys.argv[1:]
    figlet = Figlet()
    fonts = figlet.getFonts()

    if not arguments:
        font = random.choice(fonts)
    elif (
        len(arguments) == 2
        and arguments[0] in {"-f", "--font"}
        and arguments[1] in fonts
    ):
        font = arguments[1]
    else:
        sys.exit("Invalid usage")

    figlet.setFont(font=font)
    text = input("Text: ")
    print(figlet.renderText(text), end="")


if __name__ == "__main__":
    main()
