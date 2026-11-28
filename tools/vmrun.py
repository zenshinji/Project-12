#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""A small headless VM interpreter for checking compiled Jack programs.

    uv run tools/vmrun.py out/vm/Seven
    uv run tools/vmrun.py out/vm/ConvertToBin --ram 8000=1234
    uv run tools/vmrun.py out/vm/Average --ints 3,10,20,31
    uv run tools/vmrun.py out/vm/Square --keys 0:30,132:5,0:5,81:1

It loads every .vm file in the folder and starts the program the way the VM
emulator does: at Sys.init. If your Sys.vm defines it, that runs; otherwise a
built-in boot calls the .init function of each of your OS classes that has one
(Memory, Math, Screen, Output, Keyboard), then Main.main.

Project 12 change: a call goes to your compiled VM function when the folder
defines it, and falls back to the Python routine below only when it does not.
That is the same rule the emulator uses with its built-in OS, so a folder with
only your Memory.vm exercises your Memory and nothing else of yours. The
Python fallbacks cannot read the objects your own String class builds, so mix
your String.vm only with other classes of yours (or none). Screen is a stub
that draws nothing. Use this for quick checks; the final check is still the
VM emulator in the web IDE, which is what the handout asks for.

Arithmetic wraps to 16 bits as on the Hack computer. The run stops when
Main.main returns, when Sys.halt is called, or after --max-steps VM commands.
"""
import argparse
import sys
from pathlib import Path

MASK = 0xFFFF


def s16(v: int) -> int:
    """Wrap to a signed 16-bit value."""
    v &= MASK
    return v - 0x10000 if v & 0x8000 else v


class VMError(Exception):
    pass


class Machine:
    SP, LCL, ARG, THIS, THAT = 0, 1, 2, 3, 4

    def __init__(self, folder: Path, ints=(), keys=(), max_steps=20_000_000):
        self.ram = [0] * 32768
        self.funcs: dict[str, tuple[int, list]] = {}   # name -> (n_locals, code)
        self.statics: dict[tuple[str, int], int] = {}
        self.next_static = 16
        self.heap_next = 2048
        self.strings: dict[int, list[str]] = {}
        self.out: list[str] = []
        self.ints = list(ints)
        self.keys = [(k, n) for k, n in keys]
        self.key_calls = 0
        self.max_steps = max_steps
        self.steps = 0
        self.halted = False
        self.sys_error = None
        for vm in sorted(folder.glob("*.vm")):
            self._load(vm)
        if "Main.main" not in self.funcs:
            raise VMError("Main.main is not defined")
        # The emulator's built-in Array sits on top of Memory. When you compiled a
        # Memory but not an Array, do the same, so Array.new reaches your alloc.
        if "Memory.alloc" in self.funcs and "Array.new" not in self.funcs:
            self.funcs["Array.new"] = (0, [("_labels", {}), ("push", "argument", "0", "Array"),
                                           ("call", "Memory.alloc", "1", "Array"), ("return", "Array")])
        if "Memory.deAlloc" in self.funcs and "Array.dispose" not in self.funcs:
            self.funcs["Array.dispose"] = (0, [("_labels", {}), ("push", "argument", "0", "Array"),
                                               ("call", "Memory.deAlloc", "1", "Array"), ("pop", "temp", "0", "Array"),
                                               ("push", "constant", "0", "Array"), ("return", "Array")])
        if "Sys.init" not in self.funcs:
            # The emulator's built-in Sys.init calls Memory, Math, Screen, Output and
            # Keyboard .init, then Main.main. A function you compiled replaces the
            # built-in one, so your Memory.init (and so on) runs here too.
            code = [("_labels", {})]
            for c in ("Memory", "Math", "Screen", "Output", "Keyboard"):
                if f"{c}.init" in self.funcs:
                    code += [("call", f"{c}.init", "0", "Sys"), ("pop", "temp", "0", "Sys")]
            code += [("call", "Main.main", "0", "Sys"), ("pop", "temp", "0", "Sys"),
                     ("call", "Sys.halt", "0", "Sys"), ("pop", "temp", "0", "Sys"),
                     ("push", "constant", "0", "Sys"), ("return", "Sys")]
            self.funcs["Sys.init"] = (0, code)
        self.entry = "Sys.init"

    # ---- loading -------------------------------------------------------------

    def _load(self, path: Path):
        cls = path.stem
        current = None
        for lineno, raw in enumerate(path.read_text().splitlines(), 1):
            line = raw.split("//")[0].strip()
            if not line:
                continue
            parts = line.split()
            if parts[0] == "function":
                name, n = parts[1], int(parts[2])
                if name in self.funcs:
                    raise VMError(f"{path.name}:{lineno}: function {name} defined twice")
                current = (n, [])
                self.funcs[name] = current
                current[1].append(("_labels", {}))
                continue
            if current is None:
                raise VMError(f"{path.name}:{lineno}: command outside a function: {line}")
            code = current[1]
            if parts[0] == "label":
                code[0][1][parts[1]] = len(code) - 1
                continue
            code.append((parts[0], *parts[1:], cls))

    # ---- memory helpers ------------------------------------------------------

    def alloc(self, size: int) -> int:
        size = max(1, size)
        addr = self.heap_next
        self.heap_next += size
        if self.heap_next > 16384:
            raise VMError("heap exhausted (the real OS would recycle freed blocks; this runner does not)")
        return addr

    def push(self, v):
        self.ram[self.ram[0]] = s16(v)
        self.ram[0] += 1

    def pop(self):
        self.ram[0] -= 1
        if self.ram[0] < 256:
            raise VMError("stack underflow")
        return self.ram[self.ram[0]]

    def static_addr(self, cls, i):
        key = (cls, i)
        if key not in self.statics:
            self.statics[key] = self.next_static
            self.next_static += 1
            if self.next_static > 256:
                raise VMError("more than 240 static variables")
        return self.statics[key]

    def addr(self, seg, i, cls):
        r = self.ram
        if seg == "local":
            return r[1] + i
        if seg == "argument":
            return r[2] + i
        if seg == "this":
            return (r[3] & MASK) + i
        if seg == "that":
            return (r[4] & MASK) + i
        if seg == "pointer":
            return 3 + i
        if seg == "temp":
            return 5 + i
        if seg == "static":
            return self.static_addr(cls, i)
        raise VMError(f"bad segment {seg}")

    # ---- OS routines written in Python ---------------------------------------

    def os_call(self, name, args):
        o = self.out
        if name.endswith(".init"):
            return 0
        if name == "Math.multiply":
            return s16(args[0] * args[1])
        if name == "Math.divide":
            a, b = args
            if b == 0:
                raise VMError("Math.divide by zero")
            q = abs(a) // abs(b)
            return s16(-q if (a < 0) != (b < 0) else q)
        if name == "Math.abs":
            return s16(abs(args[0]))
        if name == "Math.min":
            return min(args)
        if name == "Math.max":
            return max(args)
        if name == "Math.sqrt":
            return int(max(args[0], 0) ** 0.5)
        if name in ("Memory.alloc", "Array.new"):
            return self.alloc(args[0])
        if name in ("Memory.deAlloc", "Array.dispose"):
            return 0
        if name == "Memory.peek":
            return self.ram[args[0] & MASK]
        if name == "Memory.poke":
            self.ram[args[0] & MASK] = s16(args[1])
            return 0
        if name == "String.new":
            addr = self.alloc(1)
            self.strings[addr] = []
            return addr
        if name == "String.appendChar":
            self.strings[args[0]].append(chr(args[1] & MASK))
            return args[0]
        if name == "String.length":
            return len(self.strings[args[0]])
        if name == "String.charAt":
            return ord(self.strings[args[0]][args[1]])
        if name == "String.dispose":
            return 0
        if name == "String.newLine":
            return 128
        if name == "String.backSpace":
            return 129
        if name == "String.doubleQuote":
            return 34
        if name == "Output.printString":
            o.append("".join(self.strings[args[0]]))
            return 0
        if name == "Output.printInt":
            o.append(str(args[0]))
            return 0
        if name == "Output.printChar":
            o.append(chr(args[0] & MASK))
            return 0
        if name == "Output.println":
            o.append("\n")
            return 0
        if name in ("Output.moveCursor", "Output.backSpace"):
            return 0
        if name.startswith("Screen."):
            return 0
        if name == "Keyboard.keyPressed":
            self.key_calls += 1
            while self.keys and self.keys[0][1] <= 0:
                self.keys.pop(0)
            if not self.keys:
                return 0
            key, n = self.keys[0]
            self.keys[0] = (key, n - 1)
            return key
        if name == "Keyboard.readInt":
            o.append("".join(self.strings[args[0]]))
            if not self.ints:
                raise VMError("Keyboard.readInt: no more --ints supplied")
            v = self.ints.pop(0)
            o.append(f"{v}\n")
            return v
        if name == "Sys.wait":
            return 0
        if name == "Sys.halt":
            self.halted = True
            return 0
        if name == "Sys.error":
            raise VMError(f"Sys.error {args[0]}")
        raise VMError(f"call to undefined function {name}")

    # ---- the interpreter -----------------------------------------------------

    def run(self):
        """Run Main.main. Python errors from bad VM state are reported as VMError."""
        try:
            return self._run()
        except (KeyError, IndexError, TypeError, ValueError) as e:
            raise VMError(f"bad VM state ({type(e).__name__}: {e}); usually a wrong push/pop order or a missing String.new in the compiled code")

    def _run(self):
        r = self.ram
        r[0] = 256
        # Fake caller frame for the entry function, so its return ends the run.
        for v in ("END", 0, 0, 0, 0):
            r[r[0]] = v
            r[0] += 1
        r[2] = r[0]          # ARG = SP (main has no arguments)
        self._enter(self.entry, 0)
        func, pc = self.entry, 1
        n_locals, code = self.funcs[func]
        labels = code[0][1]
        while not self.halted:
            if pc >= len(code):
                raise VMError(f"{func}: ran off the end without return")
            self.steps += 1
            if self.steps > self.max_steps:
                raise VMError(f"stopped after {self.max_steps} steps (still running in {func})")
            ins = code[pc]
            pc += 1
            op = ins[0]
            cls = ins[-1]
            if op == "push":
                seg, i = ins[1], int(ins[2])
                if seg == "constant":
                    self.push(i)
                else:
                    self.push(r[self.addr(seg, i, cls)])
            elif op == "pop":
                seg, i = ins[1], int(ins[2])
                v = self.pop()
                r[self.addr(seg, i, cls)] = v
            elif op in ("add", "sub", "and", "or", "eq", "gt", "lt"):
                b, a = self.pop(), self.pop()
                if op == "add": v = a + b
                elif op == "sub": v = a - b
                elif op == "and": v = a & b
                elif op == "or": v = a | b
                elif op == "eq": v = -1 if a == b else 0
                elif op == "gt": v = -1 if a > b else 0
                else: v = -1 if a < b else 0
                self.push(v)
            elif op == "neg":
                self.push(-self.pop())
            elif op == "not":
                self.push(~self.pop())
            elif op == "goto":
                pc = self._label(labels, ins[1], func)
            elif op == "if-goto":
                if self.pop() != 0:
                    pc = self._label(labels, ins[1], func)
            elif op == "call":
                name, n_args = ins[1], int(ins[2])
                if name == "Sys.halt":
                    if self.sys_error is not None:
                        raise VMError(f"Sys.error {self.sys_error}")
                    self.halted = True
                    return None
                if name == "Sys.error" and n_args == 1 and self.sys_error is None:
                    self.sys_error = r[r[0] - 1]
                if name in self.funcs:
                    for v in ((func, pc), r[1], r[2], r[3], r[4]):
                        r[r[0]] = v
                        r[0] += 1
                    r[2] = r[0] - n_args - 5
                    r[1] = r[0]
                    self._enter(name, n_args)
                    func, pc = name, 1
                    n_locals, code = self.funcs[func]
                    labels = code[0][1]
                else:
                    args = [self.pop() for _ in range(n_args)][::-1]
                    self.push(self.os_call(name, args))
            elif op == "return":
                v = self.pop()
                frame_base = r[1]
                ret = r[frame_base - 5]
                r[r[2]] = v
                new_sp = r[2] + 1
                r[4], r[3], r[2], r[1] = (r[frame_base - 1], r[frame_base - 2],
                                          r[frame_base - 3], r[frame_base - 4])
                r[0] = new_sp
                if ret == "END":
                    return v
                func, pc = ret
                n_locals, code = self.funcs[func]
                labels = code[0][1]
            else:
                raise VMError(f"{func}: unknown command {ins[:-1]}")
        return None

    def _enter(self, name, n_args):
        n_locals = self.funcs[name][0]
        self.ram[1] = self.ram[0]
        for _ in range(n_locals):
            self.push(0)

    @staticmethod
    def _label(labels, label, func):
        if label not in labels:
            raise VMError(f"{func}: jump to undefined label {label}")
        return labels[label] + 1


def parse_pairs(text, sep):
    return [tuple(int(x) for x in item.split(sep)) for item in text.split(",") if item]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--ints", default="", help="values for Keyboard.readInt, comma separated")
    ap.add_argument("--keys", default="", help="key:calls pairs for Keyboard.keyPressed, e.g. 0:30,132:5,81:1")
    ap.add_argument("--ram", default="", help="initial RAM values, addr=value,addr=value")
    ap.add_argument("--max-steps", type=int, default=20_000_000)
    ap.add_argument("--dump", default="", help="print RAM range after the run, e.g. 8000-8016")
    a = ap.parse_args(argv)
    m = Machine(a.folder, [int(x) for x in a.ints.split(",") if x],
                parse_pairs(a.keys, ":"), a.max_steps)
    for addr, val in parse_pairs(a.ram, "="):
        m.ram[addr] = val
    try:
        m.run()
    except VMError as e:
        print("".join(m.out), end="")
        print(f"\nVM ERROR after {m.steps} steps: {e}")
        return 1
    print("".join(m.out), end="")
    print(f"\n[{m.steps} VM commands]")
    if a.dump:
        lo, hi = (int(x) for x in a.dump.split("-"))
        print(f"RAM[{lo}..{hi}] =", m.ram[lo:hi + 1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
