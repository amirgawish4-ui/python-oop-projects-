# GUI Digital Calculator (Python OOP)

An Object-Oriented desktop calculator written in Python with a Tkinter interface, where **the arithmetic engine lives in its own package and knows nothing about the UI**.

---

## Features

- Addition (`+`), subtraction (`-`), multiplication (`×`), and division (`÷`)
- Number buttons `0–9`, decimal point, sign toggle (`+/-`), clear (`C`), and backspace
- Two-line display showing the running expression and the current value
- Chained operations (`2 + 3 + 4 =`) and consecutive operator replacement (`5 + × 3 =` → `15`)
- Graceful error handling for division by zero, invalid input, and numeric overflow
- Full keyboard support, plus a `--console` front end that reuses the same engine
- Zero external dependencies (Python 3.8+ standard library & Tkinter only)

---

## Quick Start

```bash
# Run the GUI calculator
python main.py

# Run the console version
python main.py --console

# Run the unit tests
python -m unittest discover -s tests -v
```

*(On macOS/Linux, use `python3` if needed.)*

---

## Project Structure

```text
python-oop-projects-/
├── main.py                     # Application entry point (GUI or --console)
├── calculator/
│   ├── __init__.py             # Package exports
│   ├── errors.py               # CalculatorError and subclasses
│   ├── operations.py           # Abstract Operation + Add, Subtract, Multiply, Divide
│   ├── engine.py               # Calculator state, input handling, and evaluation
│   ├── gui.py                  # CalculatorGUI (Tkinter window, buttons, events)
│   └── cli.py                  # Console front end reusing Calculator
└── tests/
    ├── __init__.py
    ├── test_operations.py      # Unit tests for Operation subclasses & registry
    └── test_engine.py          # Unit tests for Calculator engine & edge cases
```

---

## OOP Architecture

| Concept | Location | Role |
| --- | --- | --- |
| **Abstraction** | `calculator/operations.py` (`Operation`) | Declares `execute(left, right)` without exposing implementation details. |
| **Inheritance** | `Add`, `Subtract`, `Multiply`, `Divide`, `CalculatorError` | Concrete subclasses overriding `execute()` and specific error types. |
| **Polymorphism** | `Calculator.set_operator()` / `Calculator.equals()` | Engine stores an `Operation` and calls `execute()` uniformly. |
| **Encapsulation** | `Calculator` (`calculator/engine.py`) | Private state (`_entry`, `_accumulator`, `_pending`) exposed via read-only properties and public methods. |
| **Separation of Concerns** | `engine.py` vs `gui.py` / `cli.py` | Engine has zero Tkinter imports (verified by tests) and powers both GUI and CLI. |

---

## Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `0`–`9` | Digit input |
| `.` or `,` | Decimal point |
| `+`, `-`, `*`, `/` | Operators |
| `x` or `X` | Multiply (alternative to `*`) |
| `Enter` or `=` | Evaluate (`=`) |
| `Backspace` | Delete last digit |
| `Esc` or `Delete` | Clear |
