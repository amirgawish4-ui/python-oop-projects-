"""Console front end, to show the engine is reusable without a GUI.

Run with::

    python -m calculator.cli

Type digits, ``+ - * /``, ``=``, ``c`` to clear, ``b`` for backspace, ``q`` to quit.
"""

from __future__ import annotations

from .engine import Calculator
from .errors import CalculatorError

HELP_TEXT = (
    "Console calculator. Keys: 0-9 . + - * / = c (clear) b (backspace) q (quit)"
)


def main() -> None:
    calculator = Calculator()
    print(HELP_TEXT)
    print(f"  display: {calculator.display_text}")

    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not line:
            continue
        if line.lower() in ("q", "quit", "exit"):
            break
        if line.lower() in ("h", "help", "?"):
            print(HELP_TEXT)
            continue

        for char in line:
            try:
                if char.isdigit():
                    calculator.input_digit(char)
                elif char == ".":
                    calculator.input_decimal_point()
                elif char in ("+", "-", "*", "/"):
                    calculator.set_operator(char)
                elif char == "=":
                    calculator.equals()
                elif char.lower() == "c":
                    calculator.clear()
                elif char.lower() == "b":
                    calculator.backspace()
            except CalculatorError as error:
                calculator.show_error(str(error))
                break

        expression = calculator.expression_text
        print(f"  {expression + ' ' if expression else ''}{calculator.display_text}")


if __name__ == "__main__":
    main()
