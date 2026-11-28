# Stage 4 - Output

Goal: `Output.jack` passes `OutputTest`. The character map is in the skeleton (`initMap`, `create`, `getMap`), except character `65` (`'A'`) is left as zeros (`** TO BE FILLED **`) and must be populated. You also write the cursor and the printing. (Note: like `Screen.jack`, the header comment in `Output.jack` swaps rows and pixels; 256 rows of 512 pixels is correct.)

## Answer before you write

1. The screen is 256 rows of 512 pixels, drawn from RAM[16384]. How many 16-bit words make up one pixel row? How many 8-pixel-wide characters fit in one word?
2. A character cell is 11 pixel rows tall. What are the screen word addresses of the first rows of cells (0,0), (1,0) and (0,1)?
3. Each map array holds 11 numbers, one per pixel row, with the pixels in the low 8 bits. A character in an odd column sits in the high byte of the word. How do you move a value into the high byte without a shift operator? (Multiply by 256.)

## Worked example: where does a character go?

Cell (row 2, column 5):

| Quantity | Calculation | Value |
|----------|-------------|-------|
| word of the cell's top pixel row | 16384 + 32 * (11 * 2) + 5 / 2 | 16384 + 704 + 2 = 17090 |
| which half of the word | column 5 is odd | high byte |
| word of the cell's pixel row `k` | 17090 + 32 * k | for k = 0 to 10 |

Column 4 would use the same word, low byte. Writing a half-word means keeping the other half. Read the word, clear your half with a mask, add the new bits, write it back; or clear the half and then OR.

The cursor moves one column per character; after column 63 it goes to column 0 of the next row. Decide what `println` and the last row do, then compare with `OutputTestOutput.gif`.

## What you write

### init
- Call `initMap`, set the cursor to (0, 0), and set the screen color if your drawing depends on it. `Output.init` runs before `Main.main` and after `Screen.init`.

### The cursor and the drawing
- Static variables for row, column (and the pointer into the screen if you cache it).
- `moveCursor(i, j)`: error 20 for illegal positions. The handout says it also erases the character displayed there.
- A private helper `drawChar(c)` that gets the map from `getMap(c)` and writes its 11 rows. Helpers are fine; the OS API lists only the public functions.

### The public functions
- `printChar(c)`: new line is `String.newLine()` (128) and backspace is `String.backSpace()` (129); both are special. Everything else is drawn, then the cursor advances.
- `printString(s)`: loop over `s.length()` and `s.charAt(i)`.
- `printInt(i)`: build a string with `setInt` (the `String` class from Stage 3), print it, dispose it. Or print the digits recursively and allocate nothing.
- `println`: column 0 of the next row. `backSpace`: one column back, then erase.

Hint: a cursor drawn as a filled square (the skeleton comment mentions one) is optional for the test. Erase it before moving or the screen fills with blocks.

## Test

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py compile OutputTest
```

The headless runner draws nothing, so `OutputTest` is checked in the VM emulator: load `out/OutputTest` and run. Compare the screen with `tests/OutputTest/OutputTestOutput.gif`. The test prints characters in the three screen corners, then every printable character, then `-12345`, a backspace and `6789`. Two lines deserve a look at the GIF:

- It prints `C` at (22, 0), `D` at (22, 63), then `A` straight after. That `A` lands where the cursor wraps from the last cell of the last row.
- `printInt(-12345)`, `backSpace`, `printInt(6789)` shows how far back `backSpace` moves and whether the next character overwrites cleanly.

Keep `OutputTest` in isolation first (`out/OutputTest` holds only your `Output.vm`). That shows whether the problem is in `Output` or in a neighbour.

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 4: Output passes OutputTest"
git push
```
