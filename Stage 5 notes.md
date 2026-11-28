# Stage 5 - Screen

Goal: `Screen.jack` passes `ScreenTest` (a house, a sun with rays). Pong also leans on it for the bat, the ball and the score area, so speed matters a little.

## Heads-up on the skeleton comment

The comment at the top of `Screen.jack` says "512 rows of 256 pixels". The OS API (`Appendix 6 - The Jack OS API.pdf`) has it right: **256 rows of 512 pixels**. Use 512 wide by 256 tall.

## Answer before you write

1. The screen map starts at RAM[16384] and each row is 512 pixels. How many words per row? What is the word address of pixel (x, y)?
2. Which bit of that word holds the pixel? (Bit 0 is the leftmost pixel of the word.) How do you make a word with only bit `b` set, using the table of powers of two you built for `Math`? (You can rebuild it here, or call a function from `Math`.)
3. Setting a pixel black is an OR; setting it white is an AND with the complement. What does `setColor` have to remember?

## Worked example: pixel (35, 2)

| Quantity | Calculation | Value |
|----------|-------------|-------|
| word address | 16384 + 32 * 2 + 35 / 16 | 16384 + 64 + 2 = 16450 |
| bit in the word | 35 - 16 * 2 | 3 |
| value to OR in (black) | 2^3 | 8 |

Black: `RAM[16450] = RAM[16450] | 8`. White: `RAM[16450] = RAM[16450] & ~8`.

## Worked example: line from (0, 0) to (5, 3)

Move one pixel at a time. Track `a` (steps right so far), `b` (steps down so far) and `diff = a*dy - b*dx` (dx = 5, dy = 3). Rule: if `diff < 0`, step right (`a + 1`), else step down (`b + 1`) (mirror it when going up or left).

| Pixel | a | b | diff before the move | Move |
|-------|---|---|----------------------|------|
| (0,0) | 0 | 0 | 0 | down |
| (0,1) | 0 | 1 | -5 | right |
| (1,1) | 1 | 1 | -2 | right |
| (2,1) | 2 | 1 | 1 | down |
| (2,2) | 2 | 2 | -4 | right |
| (3,2) | 3 | 2 | -1 | right |
| (4,2) | 4 | 2 | 2 | down |
| (4,3) | 4 | 3 | -3 | right |
| (5,3) | 5 | 3 | stop | |

The loop ends when `a = dx` and `b = dy`. Update `diff` by adding `dy` after a right step and subtracting `dx` after a down step, so no multiplication runs inside the loop.

## What you write

- `init`: set the color to black; keep it small.
- `clearScreen`: write 0 to every word of the screen (8192 words).
- `setColor(b)`: a static boolean.
- `drawPixel(x, y)`: the worked example. Error 7 for coordinates off the screen.
- `drawLine`: the loop above. Straight horizontal and vertical lines are the common case in `ScreenTest`; a special case for each is fine. Error 8 for bad coordinates. Handle the four directions: swap the end points so `x1 <= x2`, then the slope is up or down.
- `drawRectangle(x1, y1, x2, y2)`: one horizontal line per row from `y1` to `y2`. Error 9 for bad coordinates. Hint: a horizontal run that covers whole words can write the whole word at once instead of 16 pixels, but start with the slow version that passes.
- `drawCircle(x, y, r)`: for each `dy` from `-r` to `r`, one horizontal line from `x - sqrt(r*r - dy*dy)` to `x + sqrt(r*r - dy*dy)` at row `y + dy`. Errors 12 (center) and 13 (radius, at most 181).

## Test

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py compile ScreenTest
```

The headless runner draws nothing, so the real test is the VM emulator: load `out/ScreenTest`, select No animation, run, and compare with `tests/ScreenTest/ScreenTestOutput.gif`. Check the door and window (drawn white inside the black house), the circle for the door handle and the eight sun rays.

If a line comes out one pixel off at the ends, check whether the loop draws the last pixel before it stops.

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 5: Screen passes ScreenTest"
git push
```
