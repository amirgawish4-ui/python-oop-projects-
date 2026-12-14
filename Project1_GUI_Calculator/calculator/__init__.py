"""Digital Calculator - an OOP exercise with the logic separated from the GUI.

Package layout
--------------
errors.py      Custom exception hierarchy (one base class, specific subclasses).
operations.py  The abstract Operation class and its four concrete subclasses.
engine.py      The Calculator engine: state, input handling and evaluation.
gui.py         The Tkinter front end (CalculatorGUI).
cli.py         A small console front end that reuses the same engine.
"""

from .engine import Calculator
from .errors import (
    CalculatorError,
    DivisionByZeroError,
    InvalidInputError,
    ResultOverflowError,
)
from .operations import Add, Divide, Multiply, Operation, Subtract, get_operation

__all__ = [
    "Calculator",
    "CalculatorError",
    "DivisionByZeroError",
    "InvalidInputError",
    "ResultOverflowError",
    "Operation",
    "Add",
    "Subtract",
    "Multiply",
    "Divide",
    "get_operation",
]

__version__ = "1.0.0"
