# Test Cases

Two layers of testing are included:

1. **Automated unit tests** in `tests/`, using the standard library `unittest`
   module. They run in about 0.01 seconds and need no display.
2. **Test cases with expected results** in this document, each one executed
   against the engine. The "Actual result" column was produced by running the
   keys shown, not typed in by hand.

## Running the automated tests

```bash
python -m unittest discover -s tests -v
```

Result on this build:

```
Ran 87 tests in 0.001s

OK
```

| Test file | What it covers |
| --- | --- |
| `tests/test_operations.py` | Each operation class on its own, the abstract base class, the registry, polymorphism |
| `tests/test_engine.py` | Every key, chained operations, repeated equals, entry limits, formatting, all error paths, and the rule that the engine must not import Tkinter |

## How to read the case tables

The "Keys" column uses a compact notation for the keys pressed in order:

| Symbol in "Keys" | Key pressed |
| --- | --- |
| `0`-`9` | that digit |
| `.` | decimal point |
| `+` `-` `*` `/` | operator |
| `=` | equals |
| `c` | clear |
| `b` | backspace |
| `s` | change sign |

"Actual result" is the text on the display after the last key. When the engine
raises an error, the front end catches it and puts the message on the display,
which is what the tables show. Cases X3 and X4 call the engine directly with bad
arguments, so they show the exception text instead.

### Addition

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| A1 | 2 + 3 = | `2+3=` | 5 | 5 | PASS |
| A2 | 0.1 + 0.2 = | `0.1+0.2=` | 0.3 | 0.3 | PASS |
| A3 | -4 + 6 =  (sign then +) | `4s+6=` | 2 | 2 | PASS |
| A4 | 12 + 0 = | `12+0=` | 12 | 12 | PASS |
| A5 | 999999999999999 + 1 =  (edge: reaches 1e15) | `999999999999999+1=` | 1e+15 | 1e+15 | PASS |

### Subtraction

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| S1 | 9 - 4 = | `9-4=` | 5 | 5 | PASS |
| S2 | 4 - 9 =  (negative result) | `4-9=` | -5 | -5 | PASS |
| S3 | 5 - 5 =  (edge: zero result) | `5-5=` | 0 | 0 | PASS |
| S4 | 3 - (-2) =  (edge: subtracting a negative) | `3-2s=` | 5 | 5 | PASS |

### Multiplication

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| M1 | 6 * 7 = | `6*7=` | 42 | 42 | PASS |
| M2 | 1.5 * 2 = | `1.5*2=` | 3 | 3 | PASS |
| M3 | 9 * 0 =  (edge: multiply by zero) | `9*0=` | 0 | 0 | PASS |
| M4 | -3 * 4 = | `3s*4=` | -12 | -12 | PASS |
| M5 | 0.001 * 0.001 =  (edge: small result) | `0.001*0.001=` | 0.000001 | 0.000001 | PASS |

### Division

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| D1 | 8 / 2 = | `8/2=` | 4 | 4 | PASS |
| D2 | 1 / 3 =  (repeating decimal is rounded) | `1/3=` | 0.333333333333 | 0.333333333333 | PASS |
| D3 | 1 / 8 = | `1/8=` | 0.125 | 0.125 | PASS |
| D4 | 0 / 5 =  (edge: zero numerator) | `0/5=` | 0 | 0 | PASS |
| D5 | 5 / 0 =  (edge: division by zero) | `5/0=` | Cannot divide by zero | Cannot divide by zero | PASS |
| D6 | 0 / 0 =  (edge: division by zero) | `0/0=` | Cannot divide by zero | Cannot divide by zero | PASS |

### Chained operations and consecutive operators

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| C1 | 2 + 3 + 4 = | `2+3+4=` | 9 | 9 | PASS |
| C2 | 5 + * 3 =  (second operator replaces the first) | `5+*3=` | 15 | 15 | PASS |
| C3 | 5 + * =  (equals right after a replaced operator) | `5+*=` | 25 | 25 | PASS |
| C4 | 2 + 3 = then + 4 =  (continue after equals) | `2+3=+4=` | 9 | 9 | PASS |
| C5 | 10 - 2 * 3 =  (left to right, as on a desk calculator) | `10-2*3=` | 24 | 24 | PASS |
| C6 | 2 + 3 = =  (repeat the last operation) | `2+3==` | 8 | 8 | PASS |
| C7 | 2 + 3 = = =  (repeat twice) | `2+3===` | 11 | 11 | PASS |
| C8 | 7 * then / 2 =  (operator swapped before any number) | `7*/2=` | 3.5 | 3.5 | PASS |
| C9 | 1 / 3 * 3 =  (edge: full precision kept behind the rounded display) | `1/3*3=` | 1 | 1 | PASS |

### Number entry, backspace and clear

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| E1 | 0 0 7  (edge: leading zeros) | `007` | 7 | 7 | PASS |
| E2 | 1 . 2 . 3  (edge: second decimal point ignored) | `1.2.3` | 1.23 | 1.23 | PASS |
| E3 | . 5  (decimal point first) | `.5` | 0.5 | 0.5 | PASS |
| E4 | 1 2 .  (trailing point kept while typing) | `12.` | 12. | 12. | PASS |
| E5 | type 16 digits (edge: 15 digit limit) | `1234567890123456` | 123456789012345 | 123456789012345 | PASS |
| E6 | 1 2 3 backspace | `123b` | 12 | 12 | PASS |
| E7 | 1 backspace  (edge: back to zero) | `1b` | 0 | 0 | PASS |
| E8 | 2 + 3 = backspace  (edge: ignored after a result) | `2+3=b` | 5 | 5 | PASS |
| E9 | 5 change-sign | `5s` | -5 | -5 | PASS |
| E10 | 5 change-sign twice | `5ss` | 5 | 5 | PASS |
| E11 | 0 change-sign  (edge: no negative zero) | `0s` | 0 | 0 | PASS |
| E12 | 1 2 + 3 C  (clear) | `12+3c` | 0 | 0 | PASS |
| E13 | 5 =  (edge: equals with no operator) | `5=` | 5 | 5 | PASS |
| E14 | 2 + 3 = then 5  (typing starts a new number) | `2+3=5` | 5 | 5 | PASS |

### Error handling and recovery

| ID | Test case | Keys | Expected result | Actual result | Status |
|----|-----------|------|-----------------|---------------|--------|
| X1 | 5 / 0 = then 7  (typing recovers from the error) | `5/0=7` | 7 | 7 | PASS |
| X2 | 999999999999999 * then = 25 times (edge: overflow) | see description | Result is too large to display | Result is too large to display | PASS |
| X3 | unknown digit passed to the engine (edge: invalid input) | see description | ERROR: Not a digit: 'x' | ERROR: Not a digit: 'x' | PASS |
| X4 | unknown operator passed to the engine | see description | ERROR: Unknown operator: '%' | ERROR: Unknown operator: '%' | PASS |

TOTAL 47/47

---

## Manual interface checks

These need the window open (`python main.py`). Each one is a quick visual check.

| ID | Steps | Expected |
| --- | --- | --- |
| G1 | Start the program | Window opens centred, display shows `0`, all 18 buttons visible |
| G2 | Click `7` `8` `9` | Display grows `7`, `78`, `789` |
| G3 | Click `1` `2` `×` `3` | Top line reads `12 × 3`, bottom line `3` |
| G4 | Click `=` | Bottom line `36`, top line `12 × 3 =` |
| G5 | Type `4` `5` `6` on the keyboard, then `Enter` | Display shows `456`; the buttons respond to the same keys |
| G6 | Click `C` | Display back to `0`, top line empty |
| G7 | Type a 16 digit number | The display stops at 15 digits and the digits shrink to fit |
| G8 | Click `5` `÷` `0` `=` | Red message `Cannot divide by zero`; pressing any digit returns to normal |
| G9 | Click `Backspace` on an empty entry | Nothing happens, no crash |
| G10 | Resize the window | Buttons and display grow with the window; nothing overlaps or is cut off |

## What is not covered by automated tests

The Tkinter window itself. Widget layout, colours and click routing were checked
by hand with the manual table above, because `unittest` has no display to draw
into. All of the behaviour behind the buttons is covered by the automated tests.
