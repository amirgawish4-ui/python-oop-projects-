# User Guide: GUI Digital Calculator

![The calculator window after typing 12 x 3 =](screenshot.png)

## Starting the program

Open a terminal in the project folder and run:

```bat
python main.py
```

On Windows you can also double-click `main.py`. The calculator window opens in
the middle of the screen. Close it with the window's X button, or press
`Alt`+`F4`.

## The display

The display has two lines.

* **Top line (small, grey):** the running expression, for example `12 × 3 =`.
  It shows what the calculator is about to do, or what it just did.
* **Bottom line (large, white):** the number you are typing, or the result.

When a number is too long for the window, the digits shrink instead of being cut
off.

## Buttons

| Button | Name | What it does |
| --- | --- | --- |
| `0` to `9` | Digits | Types a digit. A new number starts after an operator, after `=` and after an error. |
| `.` | Decimal point | Adds a decimal point. A second point in the same number is ignored. |
| `C` | Clear | Resets everything: display to 0, expression cleared. |
| `⌫` | Backspace | Deletes the last digit typed. After a result it does nothing. |
| `±` | Change sign | Flips the sign of the number on screen. |
| `+` `−` `×` `÷` | Operators | Chooses the operation. |
| `=` | Equals | Works out the pending operation. |

## Keyboard

Every button has a key.

| Key | Same as |
| --- | --- |
| `0` to `9` | digit buttons |
| `.` or `,` | decimal point |
| `+` `-` `*` `/` | the four operators |
| `Enter` or `=` | equals |
| `Backspace` | backspace |
| `Esc` or `Delete` | clear |
| `x` or `X` | multiply |

## Worked examples

**1. A simple sum.** Press `1` `2` `+` `3` `=`.
The top line shows `12 + 3 =` and the result line shows `15`.

**2. A chained sum.** Press `2` `+` `3` `+` `4` `=`.
After the second `+` the display already shows `5`, and the final result is `9`.
The calculator works left to right, like a desk calculator: `10 − 2 × 3 =`
gives `24`, not `4`.

**3. Changing your mind about the operator.** Press `5` `+` `×` `3` `=`.
The `×` replaces the `+`, so the answer is `15`.

**4. Repeating an operation.** Press `2` `+` `3` `=` and then `=` again.
The first `=` gives `5`, the second adds 3 again and gives `8`.

**5. A decimal answer.** Press `1` `÷` `3` `=`.
The display shows `0.333333333333`. Results are rounded to 12 significant
digits, so `0.1 + 0.2` shows `0.3` rather than a long trail of digits.

**6. Starting over.** Press `C` at any time. Everything is cleared.

## Error messages

| Message on the display | Why it appears | How to continue |
| --- | --- | --- |
| `Cannot divide by zero` | You divided by 0. | Press `C`, or just start typing a new number. |
| `Result is too large to display` | The result is beyond the range the display can show (above about 1×10^308). | Press `C` and start again. |

An error message clears itself as soon as you type a digit or press `C`.

## Good to know

* **Digits:** up to 15 digits can be typed into one number.
* **Precision:** results are shown with 12 significant digits. The engine keeps
  the full floating point value, so `1 ÷ 3 × 3 =` returns `1`.
* **Very large or very small results** switch to scientific notation, for
  example `1e+15` or `1e-10`.
* **No percentage key.** The brief does not ask for one.

## Console version

If you want to use the same calculator without a window:

```bash
python main.py --console
```

Type digits, operators, `=` for equals, `c` to clear, `b` for backspace, and
`q` to quit.
