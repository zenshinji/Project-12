# Stage 2 - Math

Goal: `Math.jack` passes `MathTest`. Your compiler turns `*` and `/` into `call Math.multiply 2` and `call Math.divide 2`, so every later stage depends on this class.

## Answer before you write

1. The skeleton has `static int n` and `static Array powersOfTwo`. What would a table of 2^0 ... 2^15 save you from computing?
2. Inside `Math.multiply`, what happens if you write `x * y`? (Your own compiler answers it.)
3. A 16-bit integer ranges from -32768 to 32767. What is `32767 + 1`?

## Worked example 1: 11 x 6 with one addition per set bit

`y = 6` is `0110` in binary. Walk the bits of `y` from the lowest. Keep a **shifted x**, which doubles each step, and a **sum**.

| Bit | Bit of y | shifted x | sum after the step |
|-----|----------|-----------|--------------------|
| 0 | 0 | 11 | 0 |
| 1 | 1 | 22 | 22 |
| 2 | 1 | 44 | 66 |
| 3 | 0 | 88 | 66 |

`11 * 6 = 66`. Doubling is `x + x`, so nothing here needs a multiply. Testing whether bit `j` of `y` is set is `y & (2^j)`, which is where the table of powers of two helps. Sixteen steps cover every `y`.

## Worked example 2: 100 / 7 by doubling

Recursive idea: if `y > x` the answer is 0. Otherwise find `q = divide(x, 2y)`, then the answer is `2q` or `2q + 1`.

| Call | x | y | Returns |
|------|---|---|---------|
| 1 | 100 | 7 | waits for call 2 |
| 2 | 100 | 14 | waits for call 3 |
| 3 | 100 | 28 | waits for call 4 |
| 4 | 100 | 56 | waits for call 5 |
| 5 | 100 | 112 | 0 (112 > 100) |

Unwinding: call 4 has `q = 0`; is `x - 2*q*y = 100` still at least `y = 56`? yes, so it returns `2*0 + 1 = 1`. Call 3: `q = 1`, `x - 2*1*28 = 44`, is 44 at least 28? yes, returns 3. Call 2: `q = 3`, `100 - 2*3*14 = 16`, is 16 at least 14? yes, returns 7. Call 1: `q = 7`, `100 - 2*7*7 = 2`, is 2 at least 7? no, returns 14. `100 / 7 = 14`.

`2*q*y` is a multiplication. `divide` may call `Math.multiply`, since `multiply` never calls `divide`, but each level of the recursion pays for a call. Decide whether to carry the value up the recursion instead.

## What you write

### init, abs, min, max
- `init`: fill `powersOfTwo` (an `Array.new(16)`), set `n`. `Math.init` runs before `Main.main`.
- `abs`, `min`, `max`: one `if` each.

### multiply
- The 16-step loop from example 1. Handle negative inputs: work with signs and magnitudes, or let two's complement do the work (try a negative `x` and a negative `y` against `MathTest` cells 8001 and 8006).
- Never use `*` or `/` inside `multiply`: the compiler turns each into a call to `Math.multiply`, which calls itself forever. Likewise no `/` inside `divide`.

### divide
- Recursion from example 2 on magnitudes, then fix the sign. Error 3 for a zero divisor.
- Trap: `2 * y` overflows when `y` is above 16383. The sum goes negative. Test for `y < 0` after doubling and treat it as "bigger than `x`".

### sqrt
- Search for `y` with `y*y <= x` bit by bit, from the high bit down: try adding `2^j` to the answer, keep it if the square does not exceed `x`. Error 4 for a negative input.
- Trap: `(y + 2^j)^2` overflows for large `x` (`sqrt(32767)` is in `MathTest`). A square that overflows goes negative, so test `> 0` as well as `<= x`.

## Test

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py run MathTest
```

`MathTest` writes 14 values to `RAM[8000]` through `RAM[8013]`; the expected row is in `tests/MathTest/MathTest.cmp`: 6, -180, -18000, -18000, 0, 3, -3000, 0, 3, 181, 123, 123, 27, 32767. A failing line names the cell and the expected value. `Main.jack` has a comment beside each cell naming the operation.

Then the real test: load `out/MathTest/MathTest.tst` in the VM emulator and run until the comparison ends.

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 2: Math passes MathTest"
git push
```
