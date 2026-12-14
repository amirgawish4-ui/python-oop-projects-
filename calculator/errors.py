"""Exception hierarchy used by the calculator.

All errors raised by the package inherit from :class:`CalculatorError`, so a
front end can handle every calculator problem with a single ``except`` clause
while still being able to react to a specific failure when it wants to.
"""

from __future__ import annotations


class CalculatorError(Exception):
    """Base class for every error raised by the calculator."""


class InvalidInputError(CalculatorError):
    """The user pressed something the calculator cannot interpret."""


class DivisionByZeroError(CalculatorError):
    """A division was attempted with a zero divisor."""


class ResultOverflowError(CalculatorError):
    """The result of an operation is too large (or not a finite number)."""
