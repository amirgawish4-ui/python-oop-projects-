"""The calculator engine: all of the arithmetic, none of the pixels.

The engine is a small state machine.  It knows four things:

* ``_entry``          the digits currently typed (a string, so "12." and "0.50"
                      survive exactly as typed until they are evaluated),
* ``_accumulator``    the left-hand value waiting for an operator,
* ``_pending``        the Operation that is waiting for its right-hand operand,
* ``_start_new_entry`` whether the next digit starts a fresh number (true right
                      after an operator or an equals) or appends to the current
                      one,
* ``_exact``          the full precision value behind a rounded display text, so
                      that ``1 / 3 =`` shows 0.333333333333 while a following
                      ``* 3 =`` still gives exactly 1.

Nothing here imports Tkinter, so the engine can be tested and reused without a
screen - that is the "separation of concerns" part of the design.
"""

from __future__ import annotations

import math

from .errors import CalculatorError, InvalidInputError, ResultOverflowError
from .operations import Operation, get_operation

#: Significant digits kept when a result is shown (hides float noise such as
#: 0.1 + 0.2 = 0.30000000000000004).
DEFAULT_PRECISION = 12

#: How many digits the user may type into a single number.
MAX_ENTRY_DIGITS = 15


class Calculator:
    """Core engine: holds the current value, applies operations, manages state."""

    def __init__(self, precision: int = DEFAULT_PRECISION) -> None:
        if precision < 1:
            raise ValueError("precision must be at least 1")
        self._precision = precision
        self._entry = "0"
        self._exact: float | None = None
        self._accumulator: float | None = None
        self._pending: Operation | None = None
        self._start_new_entry = True
        self._error: str | None = None
        self._last_operation: Operation | None = None
        self._last_operand: float | None = None
        self._expression = ""

    # ------------------------------------------------------------------
    # Read-only view of the state (encapsulation: state is private, reading
    # goes through properties)
    # ------------------------------------------------------------------
    @property
    def display_text(self) -> str:
        """What the big display should show right now."""
        return self._error if self._error is not None else self._entry

    @property
    def expression_text(self) -> str:
        """The running expression, e.g. ``12 + 5 =``."""
        return self._expression

    @property
    def is_error(self) -> bool:
        """True while an error message is on the display."""
        return self._error is not None

    @property
    def pending_operation(self) -> Operation | None:
        """The operation waiting for its right-hand operand, if any."""
        return self._pending

    @property
    def current_value(self) -> float:
        """The number currently on the display, as a float.

        When the display shows a rounded result, the unrounded value is used,
        so chained calculations do not pick up rounding error.
        """
        if self._exact is not None:
            return self._exact
        try:
            return float(self._entry)
        except ValueError:
            return 0.0

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    def input_digit(self, digit: str) -> None:
        """Append one digit (``"0"``-``"9"``) to the current number."""
        if len(digit) != 1 or digit not in "0123456789":
            raise InvalidInputError(f"Not a digit: {digit!r}")

        if self._error is not None:
            self.clear()

        if self._start_new_entry or "e" in self._entry:
            # A result in scientific notation is replaced, never appended to.
            if self._pending is None:
                self._expression = ""
                self._last_operation = None
                self._last_operand = None
            self._entry = digit
            self._exact = None
            self._start_new_entry = False
        elif self._entry == "0":
            self._entry = digit
        elif self._count_digits() < MAX_ENTRY_DIGITS:
            self._entry += digit

        self._sync_expression()

    def input_decimal_point(self) -> None:
        """Add a decimal point to the current number (at most one)."""
        if self._error is not None:
            self.clear()

        if self._start_new_entry or "e" in self._entry:
            if self._pending is None:
                self._expression = ""
                self._last_operation = None
                self._last_operand = None
            self._entry = "0."
            self._exact = None
            self._start_new_entry = False
        elif "." not in self._entry:
            self._entry += "."

        self._sync_expression()

    def set_operator(self, symbol: str) -> None:
        """Apply ``symbol`` to the value on screen.

        If an operation is already pending and the user has typed a new number,
        the pending operation is evaluated first (chained operations).  If no
        number was typed, the operator is simply replaced, which is how
        consecutive operators such as ``5 + *`` behave sensibly.
        """
        operation = get_operation(symbol)
        if self._error is not None:
            return

        if self._pending is not None and not self._start_new_entry:
            # Chained: "2 + 3 +" evaluates 2 + 3 before waiting for the next one.
            self._accumulator = self._apply(
                self._pending, self._left_operand(), self.current_value
            )
            self._entry = self._format(self._accumulator)
            self._exact = self._accumulator
        elif self._pending is None:
            self._accumulator = self.current_value

        self._pending = operation
        self._start_new_entry = True
        self._last_operation = None
        self._last_operand = None
        self._sync_expression()

    def equals(self) -> None:
        """Evaluate the pending operation.

        Pressing equals again repeats the last operation, the way desk
        calculators do (``2 + 3 =`` then ``=`` gives 8).
        """
        if self._error is not None:
            return

        if self._pending is not None:
            left = self._left_operand()
            right = self.current_value
            result = self._apply(self._pending, left, right)
            self._expression = (
                f"{self._format(left)} {self._pending.label} "
                f"{self._format(right)} ="
            )
            self._last_operation = self._pending
            self._last_operand = right
            self._pending = None
        elif self._last_operation is not None and self._last_operand is not None:
            left = self.current_value
            right = self._last_operand
            result = self._apply(self._last_operation, left, right)
            self._expression = (
                f"{self._format(left)} {self._last_operation.label} "
                f"{self._format(right)} ="
            )
        else:
            return  # nothing pending and nothing to repeat

        self._accumulator = result
        self._entry = self._format(result)
        self._exact = result
        self._start_new_entry = True

    def toggle_sign(self) -> None:
        """Flip the sign of the number on the display."""
        if self._error is not None:
            return
        if self._entry == "0":
            return
        if self._entry.startswith("-"):
            self._entry = self._entry[1:]
        else:
            self._entry = "-" + self._entry
        if self._exact is not None:
            self._exact = -self._exact
        self._start_new_entry = False
        self._sync_expression()

    def backspace(self) -> None:
        """Delete the last character typed (``12`` becomes ``1``)."""
        if self._error is not None:
            self.clear()
            return
        if self._start_new_entry:
            return  # the display shows a result, not something being typed
        self._exact = None
        self._entry = self._entry[:-1]
        if self._entry in ("", "-"):
            self._entry = "0"
        self._sync_expression()

    def clear(self) -> None:
        """Reset every piece of state (the C button)."""
        self._entry = "0"
        self._exact = None
        self._accumulator = None
        self._pending = None
        self._start_new_entry = True
        self._error = None
        self._last_operation = None
        self._last_operand = None
        self._expression = ""

    def show_error(self, message: str) -> None:
        """Put an error message on the display and drop the unfinished work.

        The front end calls this after catching a :class:`CalculatorError`.
        The next digit or ``clear()`` returns the calculator to normal use.
        """
        self.clear()
        self._error = message

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _left_operand(self) -> float:
        """The value to the left of the pending operator."""
        return 0.0 if self._accumulator is None else self._accumulator

    def _apply(self, operation: Operation, left: float, right: float) -> float:
        """Run ``operation`` and reject results that are not finite numbers."""
        result = operation.execute(left, right)
        if not math.isfinite(result):
            raise ResultOverflowError("Result is too large to display")
        return result

    def _count_digits(self) -> int:
        """Number of digit characters currently typed (sign and dot excluded)."""
        return sum(1 for char in self._entry if char.isdigit())

    def _sync_expression(self) -> None:
        """Keep the expression line in step with the pending operation."""
        if self._pending is not None:
            left = self._left_operand()
            self._expression = f"{self._format(left)} {self._pending.label}"

    def _format(self, value: float) -> str:
        """Turn a float into the text shown on the display."""
        return self.format_number(value, self._precision)

    @staticmethod
    def format_number(value: float, precision: int = DEFAULT_PRECISION) -> str:
        """Format ``value`` with ``precision`` significant digits.

        Examples: ``0.30000000000000004 -> "0.3"``, ``1 / 3 -> "0.333333333333"``,
        ``1e30 -> "1e+30"``.

        Raises:
            ResultOverflowError: if the value is infinite or NaN.
        """
        if not math.isfinite(value):
            raise ResultOverflowError("Result is too large to display")
        if value == 0:
            return "0"

        magnitude = abs(value)
        if magnitude >= 1e15 or magnitude < 1e-9:
            # Very large or very small: scientific notation, e.g. "9.75e+15".
            mantissa, exponent = f"{value:.{precision - 1}e}".split("e")
            mantissa = mantissa.rstrip("0").rstrip(".")
            return f"{mantissa}e{int(exponent):+d}"

        # Everyday range: plain decimal text rounded to ``precision`` significant
        # digits, with the trailing zeros removed ("0.300000000000" -> "0.3").
        exponent = math.floor(math.log10(magnitude))
        decimals = max(0, precision - 1 - exponent)
        text = f"{value:.{decimals}f}"
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        # Drop a negative zero produced by rounding, e.g. "-0".
        return "0" if text in ("-0", "") else text


__all__ = ["Calculator", "DEFAULT_PRECISION", "MAX_ENTRY_DIGITS", "CalculatorError"]
