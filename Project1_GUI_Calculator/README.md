# GUI Digital Calculator

An Object-Oriented Programming course project: a desktop calculator written in
Python with a Tkinter interface, where **the arithmetic lives in its own package
and knows nothing about the window**.

Built for Project 1 of the "Object-Oriented Programming: Course Projects" brief.

---

## What it does

* Addition, subtraction, multiplication and division
* Number buttons 0 to 9, a decimal point, change sign, clear and backspace
* Two-line display: the running expression on top, the current number below
* Chained operations (`2 + 3 + 4 =`) and correct handling of consecutive
  operators (`5 + × 3 =` gives 15, not an error)
* Error handling for division by zero, invalid input and results that are too
  large to show
* Full keyboard support, plus a console front end that reuses the same engine

## Requirements

* Python 3.8 or newer (tested on Python 3.10 and 3.12)
* Tkinter, which ships with the official Python installers on Windows and macOS
* Nothing else. There are no third-party packages to install.

On Windows, Tkinter is included when the installer is run with the default
options (the "tcl/tk and IDLE" box ticked).

## How to run

**Windows:** double-click `main.py`, or open a terminal in this folder and run:

```bat
python main.py
```

**macOS / Linux:**

```bash
python3 main.py
```

**Console version** (same engine, no window):

```bash
python main.py --console
```

## How to run the tests

```bash
python -m unittest discover -s tests -v
```

On Windows you can also double-click `run_tests.bat`.

The suite has 86 tests and covers every operation, the chained-operation rules,
number entry, formatting, every error path, and the rule that the engine must
not import Tkinter.

## Project structure

```
Project1_GUI_Calculator/
├── main.py                     application entry point (GUI or --console)
├── run_tests.bat               runs the test suite on Windows
├── calculator/
│   ├── __init__.py             package exports
│   ├── errors.py               CalculatorError and its subclasses
│   ├── operations.py           abstract Operation + Add, Subtract, Multiply, Divide
│   ├── engine.py               Calculator: state, input handling, evaluation
│   ├── gui.py                  CalculatorGUI: window, buttons, display, events
│   └── cli.py                  console front end
├── tests/
│   ├── test_operations.py      tests for the operation classes
│   └── test_engine.py          tests for the engine, edge cases included
└── docs/
    ├── UML_Class_Diagram.png   UML class diagram (image)
    ├── UML_Class_Diagram.pdf   the same diagram as PDF
    ├── UML_Class_Diagram.dot   the diagram source (Graphviz)
    ├── USER_GUIDE.md           short user guide
    ├── TEST_CASES.md           test cases with expected and actual results
    └── DESIGN_NOTES.md         design decisions and OOP concept map
```

## Where the OOP concepts are

| Concept | Where to look | What it does |
| --- | --- | --- |
| **Abstraction** | `calculator/operations.py`, class `Operation` | Declares `execute(left, right)` and nothing else. Callers know an operation can be applied, not how. |
| **Inheritance** | `Add`, `Subtract`, `Multiply`, `Divide` | Four subclasses of `Operation`, each overriding `execute()`. `CalculatorError` has the same shape for errors. |
| **Polymorphism** | `Calculator.set_operator()` and `Calculator.equals()` | The engine stores an `Operation` and calls `execute()` on it. It never asks which operation it is holding. |
| **Encapsulation** | `Calculator` | Every field is private (`_entry`, `_accumulator`, `_pending`). The outside world reads through `display_text`, `expression_text` and `current_value`, and changes state only through the public methods. |
| **Separation of concerns** | `engine.py` vs `gui.py` | The engine imports no Tkinter. A test asserts this, and `cli.py` proves it by reusing the engine with no window. |
| **Exception handling** | `errors.py` | One base class `CalculatorError`, three specific subclasses, and a single `except` in the GUI. |

## Keyboard shortcuts

| Key | Action |
| --- | --- |
| `0` to `9` | Type a digit |
| `.` or `,` | Decimal point |
| `+` `-` `*` `/` | Operator |
| `Enter` or `=` | Equals |
| `Backspace` | Delete the last digit |
| `Esc` or `Delete` | Clear |
| `x` or `X` | Multiply (alternative to `*`) |

## Deliverables from the brief

| Brief requirement | File |
| --- | --- |
| Source code | `main.py`, `calculator/` |
| UML class diagram | `docs/UML_Class_Diagram.png` (+ `.pdf`, `.dot`) |
| Short user guide | `docs/USER_GUIDE.md` |
| Test cases for each operation, including edge cases | `tests/` and `docs/TEST_CASES.md` |
| README explaining how to build and run | this file |
| Design decisions | `docs/DESIGN_NOTES.md` |

## Troubleshooting

**`ModuleNotFoundError: No module named 'tkinter'`**
Your Python was installed without Tcl/Tk. On Windows, re-run the Python
installer, choose "Modify", and tick "tcl/tk and IDLE". On Debian or Ubuntu:
`sudo apt install python3-tk`.

**The window looks tiny or blurry on a high-DPI screen**
`main.py` already asks Windows for DPI awareness. If the text still looks soft,
check the display scaling in Windows settings.

**`python` is not recognised on Windows**
Use `py main.py` instead, or reinstall Python and tick "Add Python to PATH".
