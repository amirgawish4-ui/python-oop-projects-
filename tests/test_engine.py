"""Unit tests for the Calculator engine, including edge cases.

Run from the project folder with::

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import pathlib
import unittest

from calculator.engine import MAX_ENTRY_DIGITS, Calculator
from calculator.errors import (
    CalculatorError,
    DivisionByZeroError,
    InvalidInputError,
    ResultOverflowError,
)


def press(calculator: Calculator, keys: str) -> Calculator:
    """Feed a compact key sequence to the engine.

    ``0-9`` digit, ``.`` decimal point, ``+ - * /`` operators, ``=`` equals,
    ``c`` clear, ``b`` backspace, ``s`` change sign.
    """
    for key in keys:
        if key.isdigit():
            calculator.input_digit(key)
        elif key == ".":
            calculator.input_decimal_point()
        elif key in ("+", "-", "*", "/"):
            calculator.set_operator(key)
        elif key == "=":
            calculator.equals()
        elif key == "c":
            calculator.clear()
        elif key == "b":
            calculator.backspace()
        elif key == "s":
            calculator.toggle_sign()
        else:
            raise ValueError(f"unknown test key {key!r}")
    return calculator


class AdditionTests(unittest.TestCase):
    def test_two_plus_three(self) -> None:
        calculator = press(Calculator(), "2+3=")
        self.assertEqual(calculator.display_text, "5")
        self.assertEqual(calculator.expression_text, "2 + 3 =")

    def test_float_noise_is_hidden(self) -> None:
        calculator = press(Calculator(), "0.1+0.2=")
        self.assertEqual(calculator.display_text, "0.3")

    def test_adding_a_negative_number(self) -> None:
        calculator = press(Calculator(), "4s+6=")
        self.assertEqual(calculator.display_text, "2")

    def test_adding_zero_changes_nothing(self) -> None:
        calculator = press(Calculator(), "12+0=")
        self.assertEqual(calculator.display_text, "12")


class SubtractionTests(unittest.TestCase):
    def test_positive_result(self) -> None:
        self.assertEqual(press(Calculator(), "9-4=").display_text, "5")

    def test_negative_result(self) -> None:
        self.assertEqual(press(Calculator(), "4-9=").display_text, "-5")

    def test_same_operands(self) -> None:
        self.assertEqual(press(Calculator(), "5-5=").display_text, "0")


class MultiplicationTests(unittest.TestCase):
    def test_integers(self) -> None:
        self.assertEqual(press(Calculator(), "6*7=").display_text, "42")

    def test_decimals(self) -> None:
        self.assertEqual(press(Calculator(), "1.5*2=").display_text, "3")

    def test_times_zero(self) -> None:
        self.assertEqual(press(Calculator(), "9*0=").display_text, "0")

    def test_negative_times_positive(self) -> None:
        self.assertEqual(press(Calculator(), "3s*4=").display_text, "-12")


class DivisionTests(unittest.TestCase):
    def test_exact_division(self) -> None:
        self.assertEqual(press(Calculator(), "8/2=").display_text, "4")

    def test_repeating_decimal_is_rounded(self) -> None:
        self.assertEqual(press(Calculator(), "1/3=").display_text, "0.333333333333")

    def test_zero_divided_by_number(self) -> None:
        self.assertEqual(press(Calculator(), "0/5=").display_text, "0")

    def test_division_by_zero_raises(self) -> None:
        with self.assertRaises(DivisionByZeroError):
            press(Calculator(), "5/0=")

    def test_division_by_zero_message_and_recovery(self) -> None:
        calculator = Calculator()
        with self.assertRaises(DivisionByZeroError) as caught:
            press(calculator, "5/0=")
        calculator.show_error(str(caught.exception))

        self.assertTrue(calculator.is_error)
        self.assertEqual(calculator.display_text, "Cannot divide by zero")

        # Typing a digit clears the error and starts a fresh number.
        calculator.input_digit("7")
        self.assertFalse(calculator.is_error)
        self.assertEqual(calculator.display_text, "7")

    def test_clear_after_error(self) -> None:
        calculator = Calculator()
        calculator.show_error("Cannot divide by zero")
        calculator.clear()
        self.assertEqual(calculator.display_text, "0")
        self.assertEqual(calculator.expression_text, "")


class ChainedOperationTests(unittest.TestCase):
    def test_two_plus_three_plus_four(self) -> None:
        calculator = press(Calculator(), "2+3+4=")
        self.assertEqual(calculator.display_text, "9")

    def test_intermediate_result_is_shown(self) -> None:
        calculator = press(Calculator(), "2+3+")
        self.assertEqual(calculator.display_text, "5")
        self.assertEqual(calculator.expression_text, "5 +")

    def test_three_operators_in_a_row(self) -> None:
        self.assertEqual(press(Calculator(), "10-2*3=").display_text, "24")

    def test_consecutive_operators_replace_the_operator(self) -> None:
        self.assertEqual(press(Calculator(), "5+*3=").display_text, "15")

    def test_equals_after_replaced_operator_uses_displayed_value(self) -> None:
        self.assertEqual(press(Calculator(), "5+*=").display_text, "25")

    def test_continue_calculating_after_equals(self) -> None:
        calculator = press(Calculator(), "2+3=")
        press(calculator, "+4=")
        self.assertEqual(calculator.display_text, "9")


class EqualsTests(unittest.TestCase):
    def test_equals_without_operator_keeps_the_value(self) -> None:
        self.assertEqual(press(Calculator(), "5=").display_text, "5")

    def test_repeated_equals_repeats_the_last_operation(self) -> None:
        calculator = press(Calculator(), "2+3==")
        self.assertEqual(calculator.display_text, "8")
        calculator.equals()
        self.assertEqual(calculator.display_text, "11")

    def test_typing_after_equals_starts_a_new_number(self) -> None:
        calculator = press(Calculator(), "2+3=5")
        self.assertEqual(calculator.display_text, "5")
        self.assertEqual(calculator.expression_text, "")


class EntryTests(unittest.TestCase):
    def test_leading_zeros_are_dropped(self) -> None:
        self.assertEqual(press(Calculator(), "007").display_text, "7")

    def test_only_one_decimal_point(self) -> None:
        self.assertEqual(press(Calculator(), "1.2.3").display_text, "1.23")

    def test_decimal_point_first(self) -> None:
        self.assertEqual(press(Calculator(), ".5").display_text, "0.5")

    def test_trailing_decimal_point_is_kept_while_typing(self) -> None:
        self.assertEqual(press(Calculator(), "12.").display_text, "12.")

    def test_entry_length_is_limited(self) -> None:
        calculator = press(Calculator(), "1" * 20)
        self.assertEqual(len(calculator.display_text), MAX_ENTRY_DIGITS)

    def test_backspace_removes_one_character(self) -> None:
        self.assertEqual(press(Calculator(), "123b").display_text, "12")

    def test_backspace_down_to_zero(self) -> None:
        self.assertEqual(press(Calculator(), "1b").display_text, "0")

    def test_backspace_after_equals_is_ignored(self) -> None:
        self.assertEqual(press(Calculator(), "2+3=b").display_text, "5")

    def test_sign_toggle(self) -> None:
        self.assertEqual(press(Calculator(), "5s").display_text, "-5")
        self.assertEqual(press(Calculator(), "5ss").display_text, "5")

    def test_sign_toggle_of_zero_does_nothing(self) -> None:
        self.assertEqual(press(Calculator(), "0s").display_text, "0")

    def test_clear_resets_everything(self) -> None:
        calculator = press(Calculator(), "12+3c")
        self.assertEqual(calculator.display_text, "0")
        self.assertEqual(calculator.expression_text, "")
        self.assertIsNone(calculator.pending_operation)

    def test_invalid_digit_raises(self) -> None:
        with self.assertRaises(InvalidInputError):
            Calculator().input_digit("x")

    def test_invalid_operator_raises(self) -> None:
        with self.assertRaises(InvalidInputError):
            Calculator().set_operator("%")

    def test_full_precision_is_kept_between_operations(self) -> None:
        # The display shows 0.333333333333, but the engine keeps the exact value.
        self.assertEqual(press(Calculator(), "1/3*3=").display_text, "1")

    def test_precision_is_configurable(self) -> None:
        self.assertEqual(press(Calculator(precision=6), "1/3=").display_text, "0.333333")

    def test_precision_must_be_positive(self) -> None:
        with self.assertRaises(ValueError):
            Calculator(precision=0)


class FormattingTests(unittest.TestCase):
    def test_zero(self) -> None:
        self.assertEqual(Calculator.format_number(0), "0")

    def test_negative_zero(self) -> None:
        self.assertEqual(Calculator.format_number(-0.0), "0")

    def test_whole_number_has_no_decimal_part(self) -> None:
        self.assertEqual(Calculator.format_number(42.0), "42")

    def test_repeating_decimal(self) -> None:
        self.assertEqual(Calculator.format_number(1 / 3), "0.333333333333")

    def test_float_noise(self) -> None:
        self.assertEqual(Calculator.format_number(0.1 + 0.2), "0.3")

    def test_large_integer_stays_plain(self) -> None:
        self.assertEqual(Calculator.format_number(987654321 * 9876), "9754074074196")

    def test_trillions_stay_plain(self) -> None:
        self.assertEqual(Calculator.format_number(1e12), "1000000000000")

    def test_large_number_uses_scientific_notation(self) -> None:
        self.assertEqual(Calculator.format_number(1e30), "1e+30")

    def test_very_small_number_uses_scientific_notation(self) -> None:
        self.assertEqual(Calculator.format_number(1e-10), "1e-10")

    def test_tiny_decimal_stays_plain(self) -> None:
        self.assertEqual(Calculator.format_number(1e-7), "0.0000001")

    def test_negative_number(self) -> None:
        self.assertEqual(Calculator.format_number(-12.5), "-12.5")

    def test_infinity_is_rejected(self) -> None:
        with self.assertRaises(ResultOverflowError):
            Calculator.format_number(float("inf"))

    def test_nan_is_rejected(self) -> None:
        with self.assertRaises(ResultOverflowError):
            Calculator.format_number(float("nan"))


class OverflowTests(unittest.TestCase):
    def test_repeated_multiplication_overflows_gracefully(self) -> None:
        calculator = press(Calculator(), "999999999999999*=")
        with self.assertRaises(ResultOverflowError):
            for _ in range(25):
                calculator.equals()

    def test_overflow_is_a_calculator_error(self) -> None:
        self.assertTrue(issubclass(ResultOverflowError, CalculatorError))
        self.assertTrue(issubclass(DivisionByZeroError, CalculatorError))
        self.assertTrue(issubclass(InvalidInputError, CalculatorError))


class ArchitectureTests(unittest.TestCase):
    """The engine must not depend on the GUI (separation of concerns)."""

    def test_engine_does_not_import_tkinter(self) -> None:
        source = pathlib.Path("calculator/engine.py").read_text(encoding="utf-8")
        self.assertNotIn("tkinter", source)

    def test_operations_do_not_import_tkinter(self) -> None:
        source = pathlib.Path("calculator/operations.py").read_text(encoding="utf-8")
        self.assertNotIn("tkinter", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
