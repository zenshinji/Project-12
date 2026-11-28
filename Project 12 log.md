# Project 12 log

Newest entries first.

## 2026-11-28 (status)
- Paul created the private repo zenshinji/Project-12 and committed and pushed Stages 1 to 7 (9 commits, signed, noreply email). The GitHub entry below is superseded.
- All eight OS classes are written and `uv run tools/runtests.py run` passes. Emulator tests and the results document are still to do.
- Review finding, with Paul's approval: `Sys.wait` raised error 1 for `duration < 1`; the emulator's built-in `Sys.wait` errors only for a negative duration. Changed the test in `Sys.jack` to `duration < 0`. `Project 12.zip` predates this change; rebuild it with `sh tools/package.sh` and commit `Sys.jack`.

## 2026-11-28 (Stage 7: Pong, full-OS verification, and package)
- Ran full isolated and integrated (`--all-os`) checks across all eight OS classes (`Array`, `Keyboard`, `Math`, `Memory`, `Output`, `Screen`, `String`, `Sys`) and `Pong` (`out/Pong` compiled to 12 `.vm` files).
- Tool fix (`tools/vmrun.py`): when `Sys.vm` is loaded (`--all-os` or `Pong`), `Sys.halt` is a compiled Jack function rather than a Python `os_call`, so `vmrun.py` previously spun until `max_steps` instead of stopping as documented. Updated `Machine.__init__` / `Machine._run` to stop on `call Sys.halt` (and surface any pending `Sys.error` code as `VMError`).
- Verified headless runs: `uv run tools/runtests.py run`, `uv run tools/runtests.py run --all-os` (all 10 compile targets and 4 headless compare tests pass), `uv run tools/vmrun.py out/Pong --keys 0:10,130:3,0:5,140:3,0:5` (completes in 13,150,897 VM commands), and `sh tools/package.sh` (generated `Project 12.zip` with the eight `.jack` files). Left `CPSC5020 Project 12 Test Results.docx` untouched. Pending VM emulator `Pong` gameplay run, screenshots, and final commit.

## 2026-11-28 (Stage 6: Keyboard and Sys)
- Implemented `Keyboard.jack` (`init`, `keyPressed`, `readChar`, `readLine`, `readInt`, plus private `readRawChar`) and `Sys.jack` (`init`, `halt`, `wait`, `error`, error 1).
- Design choices (`Stage 6 notes.md`): `readLine` allocates a 80-char `String` and uses `readRawChar` so backspace on an empty string does nothing instead of erasing the prompt; `Sys.init` initializes `Memory`, `Math`, `Screen`, `Output`, and `Keyboard` in order before calling `Main.main()` and `Sys.halt()`; `Sys.wait` starts with inner loop constant `K = 100` for stopwatch calibration in the web IDE VM emulator.
- Verified compile & static VM checks: `uv run tools/runtests.py compile KeyboardTest SysTest` passed. Pending VM emulator interactive checks for `out/KeyboardTest` and `out/SysTest` (and `Sys.wait` timing calibration).

## 2026-11-28 (Stage 5: Screen)
- Implemented `Screen.jack` (`init`, `clearScreen`, `setColor`, `drawPixel`, `drawLine`, `drawRectangle`, `drawCircle`, plus private `drawHorizontal` and `drawVertical`, errors 7, 8, 9, 12, and 13).
- Design choices (`Stage 5 notes.md`): `Screen.init` builds its own 16-entry `powersOfTwo` table so `Screen` runs standalone; `drawHorizontal` and `drawRectangle` use word-aligned bitmask writes (`-powersOfTwo[b1]` for left masks and `powersOfTwo[b2 + 1] - 1` / `-1` for right masks, stepping rows by `+32`) so Pong updates quickly; `drawLine` handles horizontal, vertical, and all four diagonal quadrants via endpoint normalization; `drawCircle` clips drawn spans to `[0..511] x [0..255]`.
- Verified compile & static VM checks: `uv run tools/runtests.py compile ScreenTest` passed. Pending VM emulator run of `out/ScreenTest` against `tests/ScreenTest/ScreenTestOutput.gif`.

## 2026-11-28 (Stage 4: Output)
- Implemented `Output.jack` (`init`, `moveCursor`, `printChar`, `printString`, `printInt`, `println`, `backSpace`, private `drawCharMap`, error 20).
- Skeleton fix: filled in character `65` (`'A'`) in `Output.initMap` (`12,30,51,51,51,63,51,51,51,0,0`), which was `0,...,0 // A ** TO BE FILLED **` in the supplied skeleton, and updated `Stage 4 notes.md` to document this and the `Output.jack` header dimension typo.
- Design choices (`Stage 4 notes.md`): `drawCharMap` writes directly to `screen` (`16384`) half-words (independent of `Screen.setColor`), preserving the sibling byte with `& (~255)` for even columns and `& 255` + `* 256` for odd columns. `moveCursor` erases the target cell; `printInt` formats through `String.new(6)` and disposes it; `println` wraps row `22 -> 0` and column `63 -> 0`.
- Verified compile & static VM checks: `uv run tools/runtests.py compile OutputTest` passed. Pending VM emulator run of `out/OutputTest` against `tests/OutputTest/OutputTestOutput.gif`.

## 2026-11-28 (Stage 3: String)
- Implemented `String.jack` (`new`, `dispose`, `length`, `charAt`, `setCharAt`, `appendChar`, `eraseLastChar`, `intValue`, `setInt` with recursive helper `appendPositive`, `newLine`, `backSpace`, `doubleQuote`, errors 14–19).
- Design choices (`Stage 3 notes.md`): `String.new(0)` skips `Array.new(0)` (so `Array` error 2 is avoided) and `dispose` frees `chars` only when `maxLen > 0`; `setInt` resets `len` to 0, checks capacity against `maxLen` before writing (raising error 19 instead of falling through to error 17), handles `-32768` explicitly without negating it, and appends digits recursively in MSB-first order.
- Verified compile & static VM checks: `uv run tools/runtests.py compile StringTest` passed. Pending VM emulator run of `out/StringTest` against `tests/StringTest/StringTestOutput.gif`.

## 2026-11-28 (Stage 2: Math)
- Implemented `Math.jack` (`init`, `multiply`, `divide`, private `dividePos`, `sqrt`, `max`, `min`, `abs`, errors 3 and 4).
- Design choice (`Stage 2 notes.md`, Worked Example 2): `divide` uses a recursive helper `dividePos` that carries the remaining dividend back up in a static variable `rem` (`rem = rem - y`) instead of calling `Math.multiply` for `2 * q * y` at every recursion level. `multiply` uses the 16-step two's-complement shift-and-add loop directly; `dividePos` and `sqrt` guard 16-bit signed overflow (`y < 0` and `sq > 0`).
- Verified headless checks: `uv run tools/runtests.py run MathTest` (and `ArrayTest`, `MemoryTest`, `MemoryDiag`) passed. Pending VM emulator run of `out/MathTest/MathTest.tst`.

## 2026-11-28 (Stage 1: Array and Memory)
- Implemented `Array.jack` (`new`, `dispose`, error 2 for `size < 1`) and `Memory.jack` (`init`, `peek`, `poke`, `alloc`, `deAlloc`, errors 5 and 6).
- Design choice (`Stage 1 notes.md`, Step 4): when carving `size + 1` words from a free block leaves fewer than 2 words (`curr[0] < size + 2`), `Memory.alloc` hands out the entire block with its original size word intact and unlinks it from `freeList` (Option A), rather than skipping the block or stranding a 1-word fragment. `deAlloc` prepends freed blocks to the head of `freeList` without coalescing.
- Verified headless checks: `uv run tools/runtests.py run ArrayTest MemoryTest MemoryDiag` passed. Pending VM emulator runs of `out/ArrayTest/ArrayTest.tst` and `out/MemoryTest/MemoryTest.tst`.

## 2026-11-28 (GitHub repo)
- Opened https://github.com/new in Paul's Chrome to create the private repo `zenshinji/Project-12`. GitHub showed the sign-in page, so Claude did not create it (Claude does not enter passwords). `https://github.com/zenshinji/Project-12` returned 404 when signed out, which does not show whether it exists. Step 1 of `Project 12 repo setup.md` is Paul's. The local folder is not a git repository yet.

## 2026-11-28 (setup)
- Paul asked to set up Project 12 (the Jack OS, final project, due Sun 2026-11-29) the way earlier projects were set up, carrying Project 11 code forward. Read the Project 11 folder (compiler, stage notes, tests, runner, headless VM, packager, results template, repo setup, log), the Chapter 11 bench notes, the Project 12 handout, Appendix 6 and the Jack OS Error Codes sheet.
- The Project 12 folder held only `Project 12.pdf`. Fetched the Nand2Tetris software suite zip (v2.7) via the links on nand2tetris.org/software (the "software package" PDF links to the Google Drive file). Copied `projects/12` unchanged: eight OS skeletons into the folder root, the eight test folders into `tests/`; `projects/11/Pong` into `tests/Pong`.
- Carried forward: `JackCompiler.py`, `JackTokenizer.py`, `CompilationEngine.py`, `SymbolTable.py`, `VMWriter.py` from Project 11, unchanged, plus `Stage 0 backup (Project 11 compiler)/` with the same five files. Project 11 was not modified. The compiler compiles all eight skeletons and the test programs.
- Created: `tools/runtests.py` (modes `compile` and `run`; builds `out/<Test>/` from the test plus only the OS class under test; static VM checks; headless compare for ArrayTest, MemoryTest, MemoryDiag, MathTest), `tools/vmrun.py` (the Project 11 headless VM; now starts through a boot that calls each compiled class's `init` like the emulator's built-in `Sys.init`, and wraps Memory as Array when only Memory is compiled), `tools/os_functions.txt`, `tools/package.sh`, `tools/mkresultsdoc.py`, `CPSC5020 Project 12 Test Results.docx` (empty template, nine test pages and a results table), Stage 1 to 7 notes, `Project 12 repo setup.md`, `.gitignore`, and `Chapter 12 bench notes.html` in the course folder.
- Verified, in a scratch copy: all nine test folders fail cleanly on the skeletons (`has no return`); with throwaway reference versions of Memory, Array and Math (not saved anywhere), ArrayTest and MemoryTest passed, MemoryDiag failed at step 74 as expected for a `deAlloc` that recycles nothing, and MathTest failed on `sqrt(32767)`, so the compare path catches wrong answers. The results template was generated and its nine headings checked.
- The built-in `Sys.init` order (Memory, Math, Screen, Output, Keyboard, then Main.main) was read from `BuiltInVMCodeSource/Sys.java` in the suite zip.
- Not run: the real VM emulator in the web IDE; the web IDE's handling of a folder with your own OS classes was not checked. Not run on taizan; git setup not run.
- Notes follow the rule of a worked example first, then hints. No finished OS code is in the folder.
- Differences worth knowing: the `Screen.jack` skeleton comment swaps rows and pixels (256 rows of 512 pixels is correct). The handout does not state a submission format; `package.sh` zips the eight `.jack` files, so check Canvas.
