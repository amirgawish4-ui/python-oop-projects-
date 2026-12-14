"""
Project 1: GUI Digital Calculator
Course: Object-Oriented Programming (OOP)
Description:
    A desktop digital calculator built with Python and Tkinter that strictly
    separates calculation logic from the graphical user interface.
    Demonstrates Abstraction, Inheritance, Polymorphism, and Encapsulation.
"""

from abc import ABC, abstractmethod
import tkinter as tk
from tkinter import messagebox
import unittest


# =====================================================================
# 1. ABSTRACTION & INHERITANCE & POLYMORPHISM (Operation Hierarchy)
# =====================================================================

class Operation(ABC):
    """
    Abstract base class defining the common interface for all arithmetic operations.
    Demonstrates ABSTRACTION.
    """

    @property
    @abstractmethod
    def symbol(self) -> str:
        """Returns the mathematical symbol representing the operation."""
        pass

    @abstractmethod
    def execute(self, a: float, b: float) -> float:
        """Executes the operation on two operands and returns the result."""
        pass


class Add(Operation):
    """Concrete operation for addition."""

    @property
    def symbol(self) -> str:
        return "+"

    def execute(self, a: float, b: float) -> float:
        return a + b


class Subtract(Operation):
    """Concrete operation for subtraction."""

    @property
    def symbol(self) -> str:
        return "-"

    def execute(self, a: float, b: float) -> float:
        return a - b


class Multiply(Operation):
    """Concrete operation for multiplication."""

    @property
    def symbol(self) -> str:
        return "*"

    def execute(self, a: float, b: float) -> float:
        return a * b


class Divide(Operation):
    """Concrete operation for division with zero-division validation."""

    @property
    def symbol(self) -> str:
        return "/"

    def execute(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b


# =====================================================================
# 2. ENCAPSULATION & SEPARATION OF CONCERNS (Core Logic Engine)
# =====================================================================

class Calculator:
    """
    Core calculation engine. Holds private state, applies polymorphic operations,
    and manages chained operations without any dependency on the GUI.
    Demonstrates ENCAPSULATION and SEPARATION OF CONCERNS.
    """

    def __init__(self) -> None:
        self.__current_input: str = "0"
        self.__stored_value: float | None = None
        self.__pending_operation: Operation | None = None
        self.__expression: str = ""
        self.__reset_on_next_digit: bool = False
        self.__error_state: bool = False

        # Registry mapping operator symbols to Operation instances (Polymorphism)
        self.__operations: dict[str, Operation] = {
            "+": Add(),
            "-": Subtract(),
            "*": Multiply(),
            "/": Divide(),
        }

    # --- Public Getters for Encapsulated State ---

    @property
    def display_value(self) -> str:
        return self.__current_input

    @property
    def expression_text(self) -> str:
        return self.__expression

    @property
    def has_error(self) -> bool:
        return self.__error_state

    # --- Helper Formatting Method ---

    @staticmethod
    def __format_number(value: float) -> str:
        """Formats floats cleanly (e.g., 5.0 -> '5', 2.500000 -> '2.5')."""
        if value == int(value):
            return str(int(value))
        return f"{value:.10g}"

    # --- State Manipulation Methods ---

    def clear(self) -> None:
        """Resets the calculator to its initial state."""
        self.__current_input = "0"
        self.__stored_value = None
        self.__pending_operation = None
        self.__expression = ""
        self.__reset_on_next_digit = False
        self.__error_state = False

    def input_digit(self, digit: str) -> None:
        """Appends a digit (0-9) to the current input."""
        if digit not in "0123456789" or len(digit) != 1:
            raise ValueError(f"Invalid digit: {digit}")

        if self.__error_state:
            self.clear()

        if self.__reset_on_next_digit:
            self.__current_input = digit
            self.__reset_on_next_digit = False
            if self.__pending_operation is None:
                self.__expression = ""
        else:
            if self.__current_input == "0":
                self.__current_input = digit
            else:
                self.__current_input += digit

    def input_decimal(self) -> None:
        """Adds a decimal point if not already present in the current number."""
        if self.__error_state:
            self.clear()

        if self.__reset_on_next_digit:
            self.__current_input = "0."
            self.__reset_on_next_digit = False
            if self.__pending_operation is None:
                self.__expression = ""
            return

        if "." not in self.__current_input:
            self.__current_input += "."

    def backspace(self) -> None:
        """Removes the last character from the current input."""
        if self.__error_state:
            self.clear()
            return

        if self.__reset_on_next_digit:
            return

        if len(self.__current_input) > 1:
            self.__current_input = self.__current_input[:-1]
            if self.__current_input == "-":
                self.__current_input = "0"
        else:
            self.__current_input = "0"

    def set_operation(self, op_symbol: str) -> None:
        """
        Sets or chains an arithmetic operation.
        Handles consecutive operators gracefully by replacing the pending operator.
        """
        if op_symbol not in self.__operations:
            raise ValueError(f"Unsupported operation: {op_symbol}")

        if self.__error_state:
            self.clear()

        operation = self.__operations[op_symbol]

        # Handle consecutive operator presses (e.g., pressing '+' then '*')
        if self.__pending_operation is not None and self.__reset_on_next_digit:
            self.__pending_operation = operation
            if self.__stored_value is not None:
                self.__expression = f"{self.__format_number(self.__stored_value)} {operation.symbol}"
            return

        try:
            current_val = float(self.__current_input)
        except ValueError:
            self.__set_error("Invalid Input")
            return

        # Chained operation (e.g., 5 + 3 * -> evaluates 5 + 3 first)
        if self.__stored_value is not None and self.__pending_operation is not None:
            try:
                result = self.__pending_operation.execute(self.__stored_value, current_val)
                self.__stored_value = result
                self.__current_input = self.__format_number(result)
            except ZeroDivisionError:
                self.__set_error("Error: Div by 0")
                return
        else:
            self.__stored_value = current_val

        self.__pending_operation = operation
        self.__expression = f"{self.__format_number(self.__stored_value)} {operation.symbol}"
        self.__reset_on_next_digit = True

    def calculate(self) -> None:
        """Evaluates the pending operation and updates the display."""
        if self.__error_state:
            return

        if self.__pending_operation is None or self.__stored_value is None:
            return

        try:
            right_operand = float(self.__current_input)
            left_str = self.__format_number(self.__stored_value)
            right_str = self.__format_number(right_operand)
            op_sym = self.__pending_operation.symbol

            # Polymorphic call to execute()
            result = self.__pending_operation.execute(self.__stored_value, right_operand)

            self.__expression = f"{left_str} {op_sym} {right_str} ="
            self.__current_input = self.__format_number(result)
            self.__stored_value = None
            self.__pending_operation = None
            self.__reset_on_next_digit = True

        except ZeroDivisionError:
            self.__set_error("Error: Div by 0")
        except ValueError:
            self.__set_error("Invalid Input")

    def __set_error(self, message: str) -> None:
        """Puts the calculator into a safe error state."""
        self.__current_input = message
        self.__stored_value = None
        self.__pending_operation = None
        self.__expression = ""
        self.__reset_on_next_digit = True
        self.__error_state = True


# =====================================================================
# 3. EVENT-DRIVEN GUI (Presentation Layer)
# =====================================================================

class CalculatorGUI:
    """
    Graphical User Interface using Tkinter.
    Communicates with Calculator strictly through its public interface.
    """

    def __init__(self, root: tk.Tk, calculator: Calculator) -> None:
        self.root = root
        self.calc = calculator

        self.root.title("OOP Digital Calculator")
        self.root.geometry("340x480")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.__expression_var = tk.StringVar(value="")
        self.__display_var = tk.StringVar(value="0")

        self.__build_ui()
        self.__bind_keyboard()

    def __build_ui(self) -> None:
        """Constructs the display screen and button grid."""
        # Display Frame
        display_frame = tk.Frame(self.root, bg="#1e1e2e", padx=16, pady=20)
        display_frame.pack(fill=tk.BOTH)

        expr_label = tk.Label(
            display_frame,
            textvariable=self.__expression_var,
            font=("Segoe UI", 12),
            bg="#1e1e2e",
            fg="#a6adc8",
            anchor="e"
        )
        expr_label.pack(fill=tk.BOTH)

        main_display = tk.Label(
            display_frame,
            textvariable=self.__display_var,
            font=("Segoe UI", 28, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
            anchor="e"
        )
        main_display.pack(fill=tk.BOTH, pady=(6, 0))

        # Buttons Frame
        btn_frame = tk.Frame(self.root, bg="#1e1e2e", padx=12, pady=8)
        btn_frame.pack(expand=True, fill=tk.BOTH)

        for i in range(5):
            btn_frame.rowconfigure(i, weight=1)
        for j in range(4):
            btn_frame.columnconfigure(j, weight=1)

        # Button Layout: (text, row, col, colspan, bg_color, fg_color, command)
        buttons = [
            ("C", 0, 0, 2, "#f38ba8", "#11111b", self.__on_clear),
            ("⌫", 0, 2, 1, "#45475a", "#cdd6f4", self.__on_backspace),
            ("÷", 0, 3, 1, "#fab387", "#11111b", lambda: self.__on_operator("/")),

            ("7", 1, 0, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("7")),
            ("8", 1, 1, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("8")),
            ("9", 1, 2, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("9")),
            ("×", 1, 3, 1, "#fab387", "#11111b", lambda: self.__on_operator("*")),

            ("4", 2, 0, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("4")),
            ("5", 2, 1, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("5")),
            ("6", 2, 2, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("6")),
            ("−", 2, 3, 1, "#fab387", "#11111b", lambda: self.__on_operator("-")),

            ("1", 3, 0, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("1")),
            ("2", 3, 1, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("2")),
            ("3", 3, 2, 1, "#313244", "#cdd6f4", lambda: self.__on_digit("3")),
            ("+", 3, 3, 1, "#fab387", "#11111b", lambda: self.__on_operator("+")),

            ("0", 4, 0, 2, "#313244", "#cdd6f4", lambda: self.__on_digit("0")),
            (".", 4, 2, 1, "#313244", "#cdd6f4", self.__on_decimal),
            ("=", 4, 3, 1, "#a6e3a1", "#11111b", self.__on_equals),
        ]

        for text, r, c, span, bg, fg, cmd in buttons:
            btn = tk.Button(
                btn_frame,
                text=text,
                font=("Segoe UI", 15, "bold"),
                bg=bg,
                fg=fg,
                activebackground="#585b70",
                activeforeground="#ffffff",
                bd=0,
                relief=tk.FLAT,
                cursor="hand2",
                command=cmd
            )
            btn.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=4, pady=4)

    def __bind_keyboard(self) -> None:
        """Enables keyboard shortcuts for digits, operators, Enter, Backspace, and Escape."""
        self.root.bind("<Key>", self.__handle_keypress)

    def __handle_keypress(self, event: tk.Event) -> None:
        char = event.char
        keysym = event.keysym

        if char in "0123456789":
            self.__on_digit(char)
        elif char == ".":
            self.__on_decimal()
        elif char in "+-*/":
            self.__on_operator(char)
        elif keysym in ("Return", "KP_Enter") or char == "=":
            self.__on_equals()
        elif keysym == "BackSpace":
            self.__on_backspace()
        elif keysym in ("Escape", "Delete") or char.lower() == "c":
            self.__on_clear()

    def __refresh_display(self) -> None:
        self.__display_var.set(self.calc.display_value)
        self.__expression_var.set(self.calc.expression_text)

    # --- Event Handlers ---

    def __on_digit(self, digit: str) -> None:
        self.calc.input_digit(digit)
        self.__refresh_display()

    def __on_decimal(self) -> None:
        self.calc.input_decimal()
        self.__refresh_display()

    def __on_operator(self, op: str) -> None:
        self.calc.set_operation(op)
        self.__refresh_display()

    def __on_equals(self) -> None:
        self.calc.calculate()
        self.__refresh_display()

    def __on_clear(self) -> None:
        self.calc.clear()
        self.__refresh_display()

    def __on_backspace(self) -> None:
        self.calc.backspace()
        self.__refresh_display()


# =====================================================================
# 4. UNIT TESTS (Deliverable: Test Cases & Edge Cases)
# =====================================================================

class TestCalculatorOOP(unittest.TestCase):
    """Unit tests verifying all operations, chaining, and edge cases."""

    def setUp(self) -> None:
        self.calc = Calculator()

    def test_addition(self) -> None:
        self.calc.input_digit("7")
        self.calc.set_operation("+")
        self.calc.input_digit("5")
        self.calc.calculate()
        self.assertEqual(self.calc.display_value, "12")

    def test_subtraction(self) -> None:
        self.calc.input_digit("9")
        self.calc.set_operation("-")
        self.calc.input_digit("4")
        self.calc.calculate()
        self.assertEqual(self.calc.display_value, "5")

    def test_multiplication_and_decimals(self) -> None:
        self.calc.input_digit("2")
        self.calc.input_decimal()
        self.calc.input_digit("5")
        self.calc.set_operation("*")
        self.calc.input_digit("4")
        self.calc.calculate()
        self.assertEqual(self.calc.display_value, "10")

    def test_division(self) -> None:
        self.calc.input_digit("1")
        self.calc.input_digit("5")
        self.calc.set_operation("/")
        self.calc.input_digit("3")
        self.calc.calculate()
        self.assertEqual(self.calc.display_value, "5")

    def test_division_by_zero(self) -> None:
        self.calc.input_digit("8")
        self.calc.set_operation("/")
        self.calc.input_digit("0")
        self.calc.calculate()
        self.assertTrue(self.calc.has_error)
        self.assertEqual(self.calc.display_value, "Error: Div by 0")

    def test_chained_operations(self) -> None:
        # 5 + 3 * 2 = (5 + 3) * 2 = 16
        self.calc.input_digit("5")
        self.calc.set_operation("+")
        self.calc.input_digit("3")
        self.calc.set_operation("*")
        self.calc.input_digit("2")
        self.calc.calculate()
        self.assertEqual(self.calc.display_value, "16")

    def test_consecutive_operators(self) -> None:
        # Pressing '+' then changing mind to '-' -> 10 - 4 = 6
        self.calc.input_digit("1")
        self.calc.input_digit("0")
        self.calc.set_operation("+")
        self.calc.set_operation("-")
        self.calc.input_digit("4")
        self.calc.calculate()
        self.assertEqual(self.calc.display_value, "6")

    def test_backspace_and_clear(self) -> None:
        self.calc.input_digit("4")
        self.calc.input_digit("2")
        self.calc.backspace()
        self.assertEqual(self.calc.display_value, "4")
        self.calc.clear()
        self.assertEqual(self.calc.display_value, "0")


# =====================================================================
# 5. APPLICATION ENTRY POINT (Main)
# =====================================================================

class Main:
    """Application entry point wiring the Logic Engine to the GUI."""

    @staticmethod
    def run() -> None:
        root = tk.Tk()
        calculator_engine = Calculator()
        CalculatorGUI(root, calculator_engine)
        root.mainloop()


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        unittest.main(argv=["first-arg-is-ignored"])
    else:
        Main.run()
