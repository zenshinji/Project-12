# Stage 7 - Pong on your own OS, results document and submission

Goal: all eight OS classes together run `Pong` (compiled by your Project 11 compiler), every test has its screenshot in the results document, and `Project 12.zip` exists.

## The integrated test

`tests/Pong` is the Pong source from Project 11. `runtests.py` puts all eight of your OS classes in `out/Pong` next to it, so no call goes to the built-in OS.

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py compile Pong
```

In the VM emulator: load `out/Pong`, select No animation, run, click the screen pane, move the bat with the left and right arrows and score at least two points. Let it end with Game Over.

## If Pong misbehaves

- **Nothing draws, or the program stops at once.** Check `Sys.init`: all five `init` calls, in order, and `Main.main` last.
- **ERR followed by a number.** `Sys.error` fired. The number is in `Jack OS Error Codes.pdf`; the code in the message names the function. ERR6 is heap overflow: something allocates and never frees, or `deAlloc` does not return a block to the free list.
- **A pixel pattern that is almost right.** Compare `drawRectangle` and `drawPixel` on the 16-pixel word boundary; a bat that leaves a trail usually erases one pixel short.
- **The game is far slower than the built-in OS.** Draw rectangles word by word instead of pixel by pixel. This is the one place speed matters.
- **A number prints wrong only for large values.** Check `Math.divide`, `Math.multiply` and `String.setInt` with values near 32767 and -32767.

Isolate with the built-in OS: remove classes from `out/Pong` one at a time (or copy the folder and delete `Screen.jack`, `Screen.vm`) and rerun. Whatever works with the built-in class and fails with yours points to that class.

## Compile with `--all-os` into any test folder

```
uv run tools/runtests.py run MathTest --all-os
```

puts all eight classes in each test folder. Use it once at the end to make sure the classes work together, not just alone.

## Results document

Regenerate the empty template and fill it in:

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/mkresultsdoc.py
```

That overwrites `CPSC5020 Project 12 Test Results.docx`. Run it only if you have not started filling the file in. Open it and, for each of the nine pages, paste the screenshot into the grey box. The three compare tests take the screenshot of the emulator after the comparison ends (or the `runtests.py` PASS lines). The other six take a screenshot of the emulator screen.

## Package

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
sh tools/package.sh
```

It runs `runtests.py run` first and refuses to build the zip if anything fails. The zip holds the eight `.jack` files. Check Canvas for a submission note beyond the handout (the zip layout and whether the results document goes in the same upload).

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 7: Pong runs on the full OS; all tests pass; results document"
git push
```
