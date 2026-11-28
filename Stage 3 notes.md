# Stage 3 - String

Goal: `String.jack` passes `StringTest`. After this stage `Output.printString` and `Output.printInt` can lean on it.

## Answer before you write

1. A string is an object. Which fields does it need so that `length`, `appendChar` and `eraseLastChar` are each a few lines? (A buffer, a capacity and a count.)
2. `StringTest` starts with `String.new(0)` and calls `dispose` on it. What does `Array.new(0)` do in your `Array`, and what should `String.new(0)` do instead?
3. Jack has no `%` operator. How do you get the last decimal digit of 4807 using only `/`, `*` and `-`?

## Worked example: setInt(-307)

Build the digits from the right, using integer division by 10, then reverse them:

| Step | Value left | Last digit (value - 10 * (value / 10)) | Digit appended as a character |
|------|-----------|-----------------------------------------|-------------------------------|
| 1 | 307 | 7 | `'7'` (code 48 + 7 = 55) |
| 2 | 30 | 0 | `'0'` |
| 3 | 3 | 3 | `'3'` |
| 4 | 0 | stop | add `'-'` (45) because the value was negative |

That yields `7`, `0`, `3`, `-` in append order: backwards. Two clean ways to fix it: recurse so the higher digits are appended first, or fill from the back of a temporary buffer. Pick one.

Edge cases in this test: `-32767` (the sign comes off before the digits; `-32768` has no positive twin, so do not rely on negating it) and `0` (the loop must still write one digit).

## What you write

### Fields and constructor
- `new(maxLength)`: allocate the buffer only when `maxLength` is above 0 (an `Array.new(0)` raises error 2), set capacity, set length 0, return `this`. Error 14 for a negative length.
- `dispose`: free the buffer when there is one, then free the object (`Memory.deAlloc(this)`).

### The small methods
- `length`, `charAt(j)` (error 15), `setCharAt(j, c)` (error 16).
- `appendChar(c)`: error 17 when full; returns `this`.
- `eraseLastChar`: error 18 when empty.
- `newLine` is 128, `backSpace` is 129, `doubleQuote` is 34.

### intValue and setInt
- `intValue`: optional leading `'-'`, then digits until a non-digit. Value is `value * 10 + digit`; digit is `code - 48`.
- `setInt(val)`: the example above. Error 19 when the capacity is too small. It must reset the string first (length 0), since the test reuses `i`.

## Test

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py compile StringTest
```

The headless runner does not run `StringTest`: its Python `Output` cannot read the objects your `String` builds. The real test is the VM emulator: load the folder `out/StringTest` and run. The screen should match `tests/StringTest/StringTestOutput.gif`. The comments in `tests/StringTest/Main.jack` list each line the program prints, for example `setInt: -32767` and `intValue: -32123`.

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 3: String passes StringTest"
git push
```
