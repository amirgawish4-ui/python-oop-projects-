# Design Notes

## The one rule that shapes everything

The brief says the calculation logic must be kept separate from the GUI so the
engine can be tested and reused. That rule decides the package layout:

```
main.py            starts the program, picks the GUI or the console front end
calculator/gui.py  draws the window, forwards clicks and keys
calculator/cli.py  reads typed lines, forwards keys
calculator/engine.py   all of the state and arithmetic
calculator/operations.py  the operation classes
calculator/errors.py      the exception hierarchy
```

`engine.py` and `operations.py` import nothing from `tkinter`. A unit test reads
the source files and fails if that ever stops being true, and `cli.py` proves the
point by driving the same engine from a terminal.

## The engine as a state machine

The engine holds five pieces of state, all private:

| Field | Meaning |
| --- | --- |
| `_entry` | the digits as typed, kept as text so `12.` and `0.50` survive while typing |
| `_exact` | the full precision value behind a rounded display text |
| `_accumulator` | the left-hand value waiting for an operator |
| `_pending` | the `Operation` object waiting for its right-hand operand |
| `_start_new_entry` | whether the next digit starts a new number or appends |

That is enough to describe every state a desk calculator can be in:

| State | How you get there | What the next digit does |
| --- | --- | --- |
| **Typing** | type digits | appends to `_entry` |
| **Operator pending** | press an operator | starts a new number |
| **Result shown** | press `=` | starts a new number |
| **Error** | division by zero, overflow | clears the error, then starts a new number |

### Rules that make it behave like a real calculator

* **Chained operations.** Pressing an operator while a number is being typed
  evaluates the pending operation first, so `2 + 3 + 4 =` shows `5` after the
  second `+` and `9` at the end.
* **Consecutive operators.** Pressing an operator right after another one
  replaces the pending operation instead of computing anything. `5 + × 3 =` is
  `15`.
* **Repeated equals.** After a result, `=` repeats the last operation with the
  last right-hand operand. `2 + 3 = =` gives `8`.
* **Left to right, no precedence.** This is a desk calculator, not an expression
  parser, so `10 − 2 × 3 =` is `24`. The brief asks for chained operations, not
  for operator precedence.
* **Typing after a result** clears the expression line and starts a new number.

## Why a registry instead of if/elif

`set_operator()` receives a symbol such as `"+"`. The naive version is a chain of
`if symbol == "+": ... elif ...`, which would have to grow every time an
operation is added. Instead `operations.py` keeps a dictionary of one shared
instance per symbol:

```python
_OPERATIONS = {op.symbol: op for op in (Add(), Subtract(), Multiply(), Divide())}
```

The engine stores an `Operation` in `_pending` and calls `execute(left, right)`
on it. It never asks which operation it is holding. That is polymorphism doing
real work rather than being a checkbox: adding a fifth operation means adding a
class and one entry in the dictionary, and nothing in the engine or the GUI
changes except the keypad layout.

## The exception hierarchy

```
CalculatorError
├── InvalidInputError     bad key or bad operator symbol
├── DivisionByZeroError   divisor is zero
└── ResultOverflowError   result is infinite or not a number
```

Every failure the calculator can produce is a `CalculatorError`, so the GUI has
exactly one `except` clause:

```python
except CalculatorError as error:
    self._calculator.show_error(str(error))
```

`show_error()` puts the message on the display and drops the unfinished work. The
next digit or `C` returns the calculator to normal use, which is why an error
never leaves the app stuck.

## Number formatting

`Calculator.format_number()` is a static method, so it can be tested without an
engine and reused anywhere.

* Results are rounded to 12 significant digits. That hides binary floating point
  noise: `0.1 + 0.2` shows `0.3`, not `0.30000000000000004`.
* Trailing zeros are removed, so `42.0` shows `42`.
* Values from about 1×10⁻⁹ up to 1×10¹⁵ stay in plain decimal text, which is what
  a person expects to read. Outside that range the display switches to
  scientific notation, for example `1e+15`.
* `-0` is normalised to `0`.

**Precision is kept behind the display.** After `1 ÷ 3 =` the display shows
`0.333333333333`, but the engine remembers the unrounded value in `_exact`, so
`× 3 =` returns exactly `1`. The rounded text is only ever what the user reads,
never what the next calculation uses.

The display font shrinks to fit the width, so a long number is never cut off.

## Adding a new operation

Say the course asks for a power button. Three steps, none of them inside the
engine:

```python
class Power(Operation):            # 1. a new subclass
    symbol = "^"
    display_symbol = "^"
    name = "Power"

    def execute(self, left, right):
        return left ** right

_OPERATIONS = {                    # 2. register it
    op.symbol: op for op in (Add(), Subtract(), Multiply(), Divide(), Power())
}
```

3. Add a `"^"` button to `BUTTON_LAYOUT` and to `OPERATOR_SYMBOLS` in `gui.py`.

A test would then check `Power().execute(2, 10) == 1024` and the engine would
accept `2 ^ 10 =` without a single change to `engine.py`.

## Known limits

* Division by zero is blocked before it happens; there is no infinity display.
* Only one pending operation is kept, so the calculator cannot show a full
  history of a long expression, only the current step.
* Percentages, square roots and memory keys are not in the brief and are not
  implemented.
