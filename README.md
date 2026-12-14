# GUI Digital Calculator (Python OOP)

A desktop digital calculator built in Python with Tkinter, structured around Object-Oriented Programming (OOP) principles with strict separation between the calculation engine and the graphical user interface.

---

## Features

- **Basic Arithmetic:** Addition (`+`), subtraction (`-`), multiplication (`*`), and division (`/`)
- **Chained & Consecutive Operations:** Evaluates chained expressions (e.g., `5 + 3 * 2 = 16`) and replaces pending operators when consecutive operators are pressed
- **Error Handling:** Handles division by zero (`Error: Div by 0`) and recovers cleanly on the next input or clear
- **Editing Controls:** Decimal point, backspace, and clear (`C`)
- **Zero External Dependencies:** Uses only Python's standard library (`abc`, `tkinter`, `unittest`)
- **Built-in Unit Tests:** Includes `TestCalculatorOOP` covering core operations and edge cases

---

## Requirements

- **Python 3.10+** (uses `float | None` union type syntax)
- **Tkinter** (included with standard Python installers on Windows and macOS; on Ubuntu/Debian install `python3-tk`)

---

## How to Run

```bash
# Launch the GUI calculator
python digital_calculator_oop.py

# Run the built-in unit tests
python digital_calculator_oop.py --test
```

*(On macOS/Linux, use `python3` if needed.)*

---

## OOP Architecture

| Concept | Implementation | Description |
| --- | --- | --- |
| **Abstraction** | `Operation(ABC)` | Defines abstract `symbol` property and `execute(a, b)` method. |
| **Inheritance** | `Add`, `Subtract`, `Multiply`, `Divide` | Concrete subclasses of `Operation` implementing each arithmetic operation. |
| **Polymorphism** | `Calculator.__operations` | Maps operator symbols to `Operation` instances and calls `execute()` uniformly. |
| **Encapsulation** | `Calculator` | Private state (`__current_input`, `__stored_value`, `__pending_operation`, `__expression`) exposed via read-only properties (`display_value`, `expression_text`, `has_error`). |
| **Separation of Concerns** | `Calculator` vs `CalculatorGUI` | The calculation engine has no dependency on Tkinter; `CalculatorGUI` handles layout and events only. |
