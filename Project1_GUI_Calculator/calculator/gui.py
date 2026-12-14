"""Tkinter front end for the calculator.

This module only draws the window and forwards clicks and key presses to a
:class:`~calculator.engine.Calculator`.  It contains no arithmetic of its own,
which is why the engine can be tested without ever opening a window.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont

from .engine import Calculator
from .errors import CalculatorError

# ---------------------------------------------------------------------------
# Look and feel
# ---------------------------------------------------------------------------
BACKGROUND = "#1c1c1e"
DISPLAY_TEXT = "#ffffff"
DISPLAY_MUTED = "#8e8e93"
DIGIT_BG = "#2c2c2e"
DIGIT_ACTIVE = "#3a3a3c"
FUNCTION_BG = "#3a3a3c"
FUNCTION_ACTIVE = "#4a4a4c"
ACCENT_BG = "#ff9f0a"
ACCENT_ACTIVE = "#ffb340"
ACCENT_TEXT = "#1c1c1e"
ERROR_TEXT = "#ff6961"
BUTTON_TEXT = "#ffffff"

#: The keypad, row by row.  Each entry is ``(label, column_span)``.
BUTTON_LAYOUT: tuple[tuple[tuple[str, int], ...], ...] = (
    (("C", 1), ("\u232b", 1), ("\u00b1", 1), ("\u00f7", 1)),
    (("7", 1), ("8", 1), ("9", 1), ("\u00d7", 1)),
    (("4", 1), ("5", 1), ("6", 1), ("\u2212", 1)),
    (("1", 1), ("2", 1), ("3", 1), ("+", 1)),
    (("0", 2), (".", 1), ("=", 1)),
)

#: Keypad glyph -> operator symbol understood by the engine.
OPERATOR_SYMBOLS = {
    "\u00f7": "/",
    "\u00d7": "*",
    "\u2212": "-",
    "+": "+",
}

DIGIT_LABELS = frozenset("0123456789")

#: Display font sizes, largest first; the first one that fits the width wins.
VALUE_FONT_SIZES = (34, 30, 26, 22, 19, 16, 14)


class CalculatorGUI:
    """Window layout, buttons, display, and event handlers."""

    TITLE = "Digital Calculator"
    MIN_WIDTH = 330
    MIN_HEIGHT = 500

    def __init__(
        self, master: tk.Misc | None = None, calculator: Calculator | None = None
    ) -> None:
        self._calculator = calculator if calculator is not None else Calculator()
        self._owns_root = master is None
        self._root = tk.Tk() if master is None else master

        self._root.title(self.TITLE)
        self._root.configure(bg=BACKGROUND)
        self._root.minsize(self.MIN_WIDTH, self.MIN_HEIGHT)
        if self._owns_root:
            self._center_window(340, 540)

        self._build_fonts()
        self._value_fonts: dict[int, tkfont.Font] = {}
        self._build_display()
        self._build_keypad()
        self._bind_keys()
        self._refresh()

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def _build_fonts(self) -> None:
        family = self._pick_family()
        self._value_font = tkfont.Font(family=family, size=34, weight="bold")
        self._expression_font = tkfont.Font(family=family, size=13)
        self._button_font = tkfont.Font(family=family, size=17, weight="bold")
        self._error_font = tkfont.Font(family=family, size=15, weight="bold")

    def _pick_family(self) -> str:
        """Use a font that looks right on this machine (Windows, macOS, Linux)."""
        available = set(tkfont.families(self._root))
        for family in (
            "Segoe UI",
            "SF Pro Display",
            "Helvetica Neue",
            "DejaVu Sans",
            "Liberation Sans",
            "Arial",
        ):
            if family in available:
                return family
        return tkfont.nametofont("TkDefaultFont").actual("family")

    def _build_display(self) -> None:
        # The display gets a fixed height (measured from the fonts, so it also
        # scales with the screen DPI) so that the keypad never jumps when the
        # value font shrinks for a long number or an error message.
        line_height = self._value_font.metrics("linespace")
        expression_height = self._expression_font.metrics("linespace")

        frame = tk.Frame(
            self._root, bg=BACKGROUND, height=line_height + expression_height + 14
        )
        frame.pack(fill="x", padx=16, pady=(18, 6))
        frame.pack_propagate(False)
        self._display_frame = frame
        frame.bind("<Configure>", lambda event: self._refresh())

        self._value_label = tk.Label(
            frame,
            text="0",
            anchor="e",
            justify="right",
            bg=BACKGROUND,
            fg=DISPLAY_TEXT,
            font=self._value_font,
        )
        self._value_label.pack(side="bottom", fill="x")

        self._expression_label = tk.Label(
            frame,
            text="",
            anchor="e",
            justify="right",
            bg=BACKGROUND,
            fg=DISPLAY_MUTED,
            font=self._expression_font,
        )
        self._expression_label.pack(side="bottom", fill="x", pady=(0, 2))

    def _build_keypad(self) -> None:
        keypad = tk.Frame(self._root, bg=BACKGROUND)
        keypad.pack(fill="both", expand=True, padx=10, pady=(4, 14))

        for column in range(4):
            keypad.columnconfigure(column, weight=1, uniform="key")
        for row in range(len(BUTTON_LAYOUT)):
            keypad.rowconfigure(row, weight=1, uniform="row")

        for row_index, row in enumerate(BUTTON_LAYOUT):
            column = 0
            for label, span in row:
                button = self._make_button(keypad, label)
                button.grid(
                    row=row_index,
                    column=column,
                    columnspan=span,
                    sticky="nsew",
                    padx=4,
                    pady=4,
                )
                column += span

    def _make_button(self, parent: tk.Misc, label: str) -> tk.Button:
        if label in DIGIT_LABELS or label == ".":
            background, active, foreground = DIGIT_BG, DIGIT_ACTIVE, BUTTON_TEXT
        elif label in OPERATOR_SYMBOLS or label == "=":
            background, active, foreground = ACCENT_BG, ACCENT_ACTIVE, ACCENT_TEXT
        else:  # C, backspace, sign
            background, active, foreground = FUNCTION_BG, FUNCTION_ACTIVE, BUTTON_TEXT

        return tk.Button(
            parent,
            text=label,
            font=self._button_font,
            bg=background,
            fg=foreground,
            activebackground=active,
            activeforeground=foreground,
            relief="flat",
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            takefocus=0,
            command=lambda key=label: self._on_button(key),
        )

    def _bind_keys(self) -> None:
        self._root.bind("<Key>", self._on_key)

    def _center_window(self, width: int, height: int) -> None:
        screen_width = self._root.winfo_screenwidth()
        screen_height = self._root.winfo_screenheight()
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 3)
        self._root.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def _on_button(self, label: str) -> None:
        """Handle one keypad press (also used by the keyboard handler)."""
        try:
            if label in DIGIT_LABELS:
                self._calculator.input_digit(label)
            elif label == ".":
                self._calculator.input_decimal_point()
            elif label in OPERATOR_SYMBOLS:
                self._calculator.set_operator(OPERATOR_SYMBOLS[label])
            elif label == "=":
                self._calculator.equals()
            elif label == "C":
                self._calculator.clear()
            elif label == "\u232b":
                self._calculator.backspace()
            elif label == "\u00b1":
                self._calculator.toggle_sign()
        except CalculatorError as error:
            # Any calculator problem becomes a message on the display; the
            # next digit or C brings the calculator back to normal use.
            self._calculator.show_error(str(error))
        self._refresh()

    def _on_key(self, event: "tk.Event") -> str | None:
        """Map physical keys to the same handlers the buttons use."""
        keysym = event.keysym
        char = event.char

        if keysym in ("Return", "KP_Enter"):
            return self._press("=")
        if keysym == "BackSpace":
            return self._press("\u232b")
        if keysym in ("Escape", "Delete"):
            return self._press("C")
        if char in DIGIT_LABELS:
            return self._press(char)
        if char in (".", ","):
            return self._press(".")
        if char == "+":
            return self._press("+")
        if char == "-":
            return self._press("\u2212")
        if char in ("*", "x", "X"):
            return self._press("\u00d7")
        if char == "/":
            return self._press("\u00f7")
        if char == "=":
            return self._press("=")
        return None

    def _press(self, label: str) -> str:
        self._on_button(label)
        return "break"

    # ------------------------------------------------------------------
    # Display
    # ------------------------------------------------------------------
    def _refresh(self) -> None:
        """Copy the engine state onto the two labels."""
        value = self._calculator.display_text
        self._expression_label.configure(text=self._calculator.expression_text)
        self._value_label.configure(text=value)
        if self._calculator.is_error:
            # Error messages are prose, not digits: smaller and in warning red.
            self._value_label.configure(font=self._error_font, fg=ERROR_TEXT)
        else:
            self._value_label.configure(font=self._value_font_for(value), fg=DISPLAY_TEXT)

    def _value_font_for(self, text: str) -> tkfont.Font:
        """Pick the largest display font whose width still fits ``text``."""
        width = self._display_frame.winfo_width()
        available = width - 8 if width > 1 else self.MIN_WIDTH - 40

        family = self._value_font.cget("family")
        chosen = VALUE_FONT_SIZES[-1]
        for size in VALUE_FONT_SIZES:
            font = self._value_fonts.get(size)
            if font is None:
                font = tkfont.Font(family=family, size=size, weight="bold")
                self._value_fonts[size] = font
            chosen = size
            if font.measure(text) <= available:
                break
        return self._value_fonts[chosen]

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def run(self) -> None:
        """Start the Tk event loop (blocks until the window is closed)."""
        self._root.mainloop()


def main() -> None:
    """Convenience entry point: ``python -m calculator.gui``."""
    CalculatorGUI().run()


if __name__ == "__main__":
    main()
