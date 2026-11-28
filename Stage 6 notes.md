# Stage 6 - Keyboard and Sys

Goal: `Keyboard.jack` passes `KeyboardTest` and `Sys.jack` passes `SysTest`. Both tests need a person at the keys, so the emulator is the whole test here.

## Answer before you write

1. The keyboard is one word at RAM[24576]. What does it hold when no key is down?
2. `readChar` returns after the key is **released**, not pressed. What two loops does that suggest?
3. What must `Sys.init` call, in what order, before `Main.main`? (The emulator's built-in `Sys.init` calls `Memory.init`, `Math.init`, `Screen.init`, `Output.init`, `Keyboard.init`, then `Main.main`. Your `Sys.init` can do the same.)

## Worked example: readLine("Name: ") for the input `Jx<backspace>ack<enter>`

| Key | Action | String so far | Screen |
|-----|--------|---------------|--------|
| (start) | print the message | empty | `Name: ` |
| J | append and echo | J | `Name: J` |
| x | append and echo | Jx | `Name: Jx` |
| backspace (129) | erase the last character, move the cursor back | J | `Name: J` |
| a, c, k | append and echo | Jack | `Name: Jack` |
| newline (128) | stop; print a newline | Jack | next line |

A backspace on an empty string must do nothing. `readInt` is `readLine` followed by `intValue`.

## Worked example: calibrating Sys.wait

`Sys.wait(d)` can be a loop that burns a calibrated number of VM commands per millisecond. You find the constant by measuring:

1. Write `wait` with a nested loop: the outer loop runs `d` times, the inner loop runs `K` times.
2. Start with `K = 100`, run `SysTest` and time it with a stopwatch.
3. If `SysTest` should take 2 seconds and takes 0.5, multiply `K` by 4. Repeat until it is close.

The right `K` depends on the emulator, on the speed slider and on whether animation is on. The handout asks for "about two seconds", so one stopwatch run with No animation is enough. Error 1 for a negative duration.

## What you write

### Keyboard.jack
- `init`: nothing is required; keep the function.
- `keyPressed`: read RAM[24576] through `Memory.peek`.
- `readChar`: wait for a key down, remember it, wait for the key up, print it with `Output.printChar`, return it. A backspace or newline goes through `printChar` like any other character.
- `readLine(message)`: the example above. Build the result in a `String` (a capacity of 80 is enough for the test). The returned string is the caller's to dispose.
- `readInt(message)`: `readLine`, then `intValue`, then dispose the temporary string.

### Sys.jack
- `init`: the five `init` calls in the order above, then `Main.main()`, then `halt`.
- `halt`: an infinite loop.
- `wait(duration)`: the calibrated loop. Error 1 for a negative duration.
- `error(code)`: print `ERR`, then the code (`Output.printString`, `Output.printInt`), then `halt`.

Hint: `Sys.init` must exist. The compiled program starts there (your `tools/vmrun.py` and the emulator both do). If your `Sys.init` is empty, every other OS class stays uninitialized.

## Test

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py compile KeyboardTest SysTest
```

Then the VM emulator:

- `KeyboardTest`: load `out/KeyboardTest`, select No animation, run, click the screen pane. The program asks for the space key, the digit 3, the word JACK and the number -32123 (with backspaces welcome). Each right answer prints `ok`; the program ends with `Test completed successfully`. Compare with `tests/KeyboardTest/KeyboardTestOutput.png`.
- `SysTest`: load `out/SysTest`, run, press and release a key. The message `Time is up. Make sure that 2 seconds elapsed.` should appear about two seconds after you release it.

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 6: Keyboard and Sys pass KeyboardTest and SysTest"
git push
```
