"""Entry point for the GUI Digital Calculator.

Run it with::

    python main.py              # graphical window
    python main.py --console    # same engine, in the terminal

Requires only the Python standard library (Tkinter ships with Python on
Windows and macOS).
"""

from __future__ import annotations

import sys


def enable_windows_dpi_awareness() -> None:
    """Ask Windows for a crisp display instead of a blurry upscaled one."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:  # older Windows, or a Python build without ctypes
        pass


def main() -> int:
    if "--console" in sys.argv[1:] or "-c" in sys.argv[1:]:
        from calculator.cli import main as console_main

        console_main()
        return 0

    enable_windows_dpi_awareness()
    try:
        from calculator.gui import CalculatorGUI
    except ImportError as error:  # Tkinter is missing from this Python install
        print("Could not start the calculator:", error)
        print(
            "Tkinter is required. On Windows, re-run the Python installer and "
            "tick 'tcl/tk and IDLE'. On Linux: sudo apt install python3-tk"
        )
        return 1

    CalculatorGUI().run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
