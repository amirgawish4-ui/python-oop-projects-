"""Unit tests for the Operation hierarchy.

Run from the project folder with::

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import unittest

from calculator.errors import DivisionByZeroError, InvalidInputError
from calculator.operations import (
    Add,
    Divide,
    Multiply,
    Operation,
    Subtract,
    available_symbols,
    get_operation,
)


class OperationInterfaceTests(unittest.TestCase):
    """The abstract base class cannot be used directly."""

    def test_operation_is_abstract(self) -> None:
        with self.assertRaises(TypeError):
            Operation()  # type: ignore[abstract]

    def test_every_subclass_overrides_execute(self) -> None:
        for operation in (Add(), Subtract(), Multiply(), Divide()):
            self.assertIsNot(
                operation.execute,
                Operation.execute,
                f"{type(operation).__name__} must override execute()",
            )

    def test_operation_is_callable(self) -> None:
        self.assertEqual(Add()(2, 3), 5)
        self.assertEqual(Operation.__call__(Multiply(), 4, 5), 20)

    def test_str_returns_the_symbol(self) -> None:
        self.assertEqual(str(Divide()), "/")
        self.assertEqual(repr(Add()), "Add()")


class AddTests(unittest.TestCase):
    def test_positive_numbers(self) -> None:
        self.assertEqual(Add().execute(2, 3), 5)

    def test_negative_numbers(self) -> None:
        self.assertEqual(Add().execute(-4, 6), 2)

    def test_two_negatives(self) -> None:
        self.assertEqual(Add().execute(-4, -6), -10)

    def test_with_zero(self) -> None:
        self.assertEqual(Add().execute(0, 0), 0)
        self.assertEqual(Add().execute(7.5, 0), 7.5)

    def test_floats(self) -> None:
        self.assertAlmostEqual(Add().execute(0.1, 0.2), 0.3, places=12)


class SubtractTests(unittest.TestCase):
    def test_positive_result(self) -> None:
        self.assertEqual(Subtract().execute(9, 4), 5)

    def test_negative_result(self) -> None:
        self.assertEqual(Subtract().execute(4, 9), -5)

    def test_identical_operands(self) -> None:
        self.assertEqual(Subtract().execute(5, 5), 0)

    def test_subtracting_a_negative(self) -> None:
        self.assertEqual(Subtract().execute(3, -2), 5)


class MultiplyTests(unittest.TestCase):
    def test_integers(self) -> None:
        self.assertEqual(Multiply().execute(6, 7), 42)

    def test_negative_operand(self) -> None:
        self.assertEqual(Multiply().execute(-3, 4), -12)

    def test_by_zero(self) -> None:
        self.assertEqual(Multiply().execute(0, 5), 0)

    def test_decimals(self) -> None:
        self.assertEqual(Multiply().execute(1.5, 2), 3)


class DivideTests(unittest.TestCase):
    def test_exact_division(self) -> None:
        self.assertEqual(Divide().execute(8, 2), 4)

    def test_fraction(self) -> None:
        self.assertAlmostEqual(Divide().execute(1, 3), 1 / 3, places=12)

    def test_zero_divided_by_number(self) -> None:
        self.assertEqual(Divide().execute(0, 5), 0)

    def test_negative_division(self) -> None:
        self.assertEqual(Divide().execute(-9, 3), -3)

    def test_divide_by_zero_raises(self) -> None:
        with self.assertRaises(DivisionByZeroError):
            Divide().execute(5, 0)

    def test_divide_zero_by_zero_raises(self) -> None:
        with self.assertRaises(DivisionByZeroError):
            Divide().execute(0, 0)


class RegistryTests(unittest.TestCase):
    """The engine finds operations through the registry, never by name."""

    def test_each_symbol_maps_to_its_class(self) -> None:
        expected = {"+": Add, "-": Subtract, "*": Multiply, "/": Divide}
        for symbol, operation_class in expected.items():
            operation = get_operation(symbol)
            self.assertIsInstance(operation, operation_class)
            self.assertIsInstance(operation, Operation)  # polymorphic view

    def test_registry_returns_shared_instances(self) -> None:
        self.assertIs(get_operation("+"), get_operation("+"))

    def test_unknown_symbol_raises(self) -> None:
        with self.assertRaises(InvalidInputError):
            get_operation("%")

    def test_available_symbols(self) -> None:
        self.assertEqual(available_symbols(), ("+", "-", "*", "/"))

    def test_polymorphic_loop(self) -> None:
        # One loop, four behaviours: the caller never checks the type.
        results = [get_operation(s).execute(12, 4) for s in ("+", "-", "*", "/")]
        self.assertEqual(results, [16, 8, 48, 3])


if __name__ == "__main__":
    unittest.main(verbosity=2)
