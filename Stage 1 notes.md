# Stage 1 - Array and Memory

Goal: `Array.jack` and `Memory.jack` pass `ArrayTest`, `MemoryTest` and the extra `MemoryDiag`. Every other OS class allocates through these two, so they come first.

## What is done for you (Stage 0)

- `Stage 0 backup (Project 11 compiler)/` holds the five compiler files exactly as you finished Project 11. The working copies in this folder start identical. Project 11 was not modified.
- The eight OS files (`Array.jack` ... `Sys.jack`) are the supplied skeletons: signatures and comments, empty bodies. `Output.jack` also has its character map filled in (`initMap`, `create`, `getMap`).
- `tools/runtests.py` builds `out/<Test>/` from `tests/<Test>/` plus only the OS class under test, compiles it with `JackCompiler.py`, and checks the VM text. For `ArrayTest`, `MemoryTest`, `MemoryDiag` and `MathTest` it also runs the program in `tools/vmrun.py` and compares RAM with the `.cmp` file.
- Why one class at a time: the emulator calls its built-in OS for any function your folder does not define. A folder with only your `Memory.vm` tests only your `Memory`.

## Answer before you write

1. Where do the stack, the static variables, the heap and the screen sit in RAM? (Heap: 2048 to 16383.)
2. Jack has no instruction that reads an arbitrary address. How can a Jack program still read `RAM[8000]`? Hint: what does `r[0]` mean when `r` is an `Array` variable holding 8000? What if it held 0?
3. What must a block remember so that `deAlloc` knows its size when it receives only an address?

## Worked example: a 40-word toy heap

Toy heap: words 100 to 139. One design (yours may differ): a block starts with a **size word**; a free block's first data word is a **next** pointer (0 means none). `alloc` carves the new block from the **end** of a free block. `alloc(n)` needs `n + 1` words.

| Step | Action | Result | Free list |
|------|--------|--------|-----------|
| 0 | start | word 100 = 39, word 101 = 0 | 100 (size 39) |
| 1 | `alloc(5)`: 6 words, carved from 134 to 139 | word 134 = 5, returns 135; word 100 = 33 | 100 (size 33) |
| 2 | `alloc(3)`: 4 words, 130 to 133 | word 130 = 3, returns 131; word 100 = 29 | 100 (size 29) |
| 3 | `deAlloc(135)`: block 134 is free | word 135 = 100 (next); free-list head = 134 | 134 (size 5), 100 (size 29) |
| 4 | `alloc(4)`: needs 5 words | block 134 has 6 words; taking 5 leaves 1, too small to be a free block (needs size + next) | see below |

Step 4 is a design decision. Choose one and write it down in the log:

- Hand out the whole block 134 (5 data words for a request of 4). Free list becomes 100 only.
- Skip block 134 and carve from block 100.

Notice what each choice costs: the first wastes a word, the second leaves a block nobody can use for a 4-word request. Both are legal; the tests accept either.

## What you write

### Array.jack
- `new(size)`: a function; ask `Memory` for `size` words and return the address. Error 2 for a non-positive size (see `Jack OS Error Codes.pdf`).
- `dispose()`: a method; give `this` back to `Memory`.

### Memory.jack
- Static variables: the free-list head and the zero-based array for `peek`/`poke`.
- `init()`: build one free block spanning the whole heap. It runs before `Main.main` because the emulator's `Sys.init` calls `Memory.init` first.
- `peek`, `poke`: two lines each, using the idea from question 2.
- `alloc(size)`: error 5 for size under 1. Walk the free list for the first block big enough (first fit). Cut the block, write the size word, return the address after it. Error 6 when no block fits.
- `deAlloc(o)`: the size word sits just before `o`. Link the block into the free list. Adding it at the head is enough for the tests.

Hint: merging neighbouring free blocks is optional. Without it, a program that allocates and frees many sizes slowly fragments the heap. Pong does not need it.

Trap: `alloc` returns an `int`, `deAlloc` takes an `Array`. The compiler does no type checking, so the mismatch is harmless; the skeleton signatures are already right.

## Test

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
uv run tools/runtests.py run ArrayTest MemoryTest MemoryDiag
```

Until you start, every OS file fails with `has no return`. That is the expected starting point.

Reading `MemoryTest` failures (RAM cells 8003 to 8005 give the clue; see `tests/MemoryTest/README.txt`):

| Wrong value | Meaning |
|-------------|---------|
| `RAM[8003] = 123` | `b` has the same address as `a` |
| `RAM[8004] = 101` | `c` has the same address as `a` |
| `RAM[8004] = 110` | `c` has the same address as `b` |
| `RAM[8004] = 111` | `c` overlaps both |
| `RAM[8005] = 11` | the new `b` has the same address as `c` |

`MemoryDiag` writes `RAM[17000]` before each call. When it fails, that number names the step; `tests/MemoryTest/MemoryDiag/README.html` explains how to read it. Its reuse test frees an 8000-word block and then asks for 7000, so a `deAlloc` that forgets the block fails with error 6.

Then the real test in the VM emulator: load the `.tst` script from `out/MemoryTest` (it begins with `load`, so the folder's `.vm` files come in with it) and run it until the comparison ends. Repeat for `ArrayTest`.

## Commit

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage 1: Array and Memory pass ArrayTest, MemoryTest and MemoryDiag"
git push
```
