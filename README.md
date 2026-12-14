# Python OOP Projects

A collection of Object-Oriented Programming (OOP) course projects written in Python, emphasizing clean architecture, separation of concerns, unit testing, and thorough documentation.

---

## Projects

### 1. [GUI Digital Calculator](./Project1_GUI_Calculator)

An Object-Oriented desktop calculator built with Python and Tkinter where the arithmetic engine lives in its own package (`calculator/engine.py`) and is completely decoupled from the UI (`calculator/gui.py`), allowing a console front end (`calculator/cli.py`) to reuse the exact same engine.

**Key Highlights:**
- **OOP Architecture:** Abstraction (`Operation`), Inheritance (`Add`, `Subtract`, `Multiply`, `Divide`, `CalculatorError`), Polymorphism, Encapsulation, and Separation of Concerns.
- **Interfaces:** Desktop GUI (Tkinter) with full keyboard support, plus a `--console` mode.
- **Zero External Dependencies:** Uses only the Python standard library (Python 3.8+).
- **Tested:** 87 unit tests covering operations, chained operations, number entry, formatting, error paths, and UI decoupling.
- **Documentation:** Includes UML class diagram (`.png`, `.pdf`, `.dot`), user guide, test cases, and design notes in [`Project1_GUI_Calculator/docs/`](./Project1_GUI_Calculator/docs).

#### Quick Start

```bash
cd Project1_GUI_Calculator

# Run the GUI calculator
python main.py

# Run the console version
python main.py --console

# Run the test suite
python -m unittest discover -s tests -v
```

For full details, keyboard shortcuts, and architecture notes, see [Project1_GUI_Calculator/README.md](./Project1_GUI_Calculator/README.md).

---

## Repository Structure

```text
python-oop-projects-/
├── README.md
└── Project1_GUI_Calculator/
    ├── main.py
    ├── run_tests.bat
    ├── README.md
    ├── calculator/
    ├── tests/
    └── docs/
```
