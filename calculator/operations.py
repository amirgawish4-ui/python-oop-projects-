"""The arithmetic operations.

``Operation`` is the abstraction of the design: it promises that every
operation can be executed with two numbers, without saying how.  Each concrete
subclass overrides ``execute`` with its own formula, which is where inheritance
and polymorphism come from.  The engine never mentions ``Add`` or ``Divide``;
it only knows it is holding an ``Operation``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .errors import DivisionByZeroError, InvalidInputError


class Operation(ABC):
    """Abstract binary arithmetic operation.

    Attributes:
        symbol: The key the operation is registered under ("+", "-", "*", "/").
        display_symbol: The glyph shown in the expression line ("\u00d7", "\u00f7").
        name: A human readable name, useful in documentation and tests.
    """

    symbol: str = "?"
    display_symbol: str = ""
    name: str = "Operation"

    @abstractmethod
    def execute(self, left: float, right: float) -> float:
        """Apply the operation to ``left`` and ``right`` and return the result.

        Concrete subclasses must override this method; the abstract base class
        deliberately provides no implementation.
        """

    def __call__(self, left: float, right: float) -> float:
        """Allow an operation to be used like a function: ``add(2, 3)``."""
        return self.execute(left, right)

    @property
    def label(self) -> str:
        """The glyph to show the user (falls back to the plain symbol)."""
        return self.display_symbol or self.symbol

    def __str__(self) -> str:
        return self.symbol

    def __repr__(self) -> str:  # helpful when debugging in the console
        return f"{type(self).__name__}()"


class Add(Operation):
    """Addition."""

    symbol = "+"
    name = "Addition"

    def execute(self, left: float, right: float) -> float:
        return left + right


class Subtract(Operation):
    """Subtraction."""

    symbol = "-"
    name = "Subtraction"

    def execute(self, left: float, right: float) -> float:
        return left - right


class Multiply(Operation):
    """Multiplication."""

    symbol = "*"
    display_symbol = "\u00d7"
    name = "Multiplication"

    def execute(self, left: float, right: float) -> float:
        return left * right


class Divide(Operation):
    """Division, with its own error handling for a zero divisor."""

    symbol = "/"
    display_symbol = "\u00f7"
    name = "Division"

    def execute(self, left: float, right: float) -> float:
        if right == 0:
            raise DivisionByZeroError("Cannot divide by zero")
        return left / right


# A single shared instance of each operation: operations are stateless, so one
# object per symbol is enough.  The registry is how a key press ("+") becomes an
# Operation object without any if/elif chain in the engine.
_OPERATIONS: dict[str, Operation] = {
    op.symbol: op for op in (Add(), Subtract(), Multiply(), Divide())
}


def get_operation(symbol: str) -> Operation:
    """Return the operation registered for ``symbol``.

    Raises:
        InvalidInputError: if no operation uses that symbol.
    """
    try:
        return _OPERATIONS[symbol]
    except KeyError:
        raise InvalidInputError(f"Unknown operator: {symbol!r}") from None


def available_symbols() -> tuple[str, ...]:
    """Return the operator symbols the calculator accepts, in display order."""
    return ("+", "-", "*", "/")
