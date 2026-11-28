#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Check the Project 12 Jack OS classes with your own Project 11 compiler.

    uv run tools/runtests.py compile              compile every test folder, check the VM text
    uv run tools/runtests.py compile MathTest     only the named test(s)
    uv run tools/runtests.py run                  compile, then run headless where possible
    uv run tools/runtests.py run MemoryDiag       the extra Memory test (tests/MemoryTest/MemoryDiag)
    uv run tools/runtests.py run MemoryTest --all-os    put all eight OS classes in the folder

How a test folder is built (out/<Name>/): the supplied files from tests/<Name>/ (Main.jack,
the .tst and .cmp scripts), plus ONLY the OS class that test is about, copied from this
folder (for MathTest, Math.jack). That is the isolation the handout describes: every OS
call your class does not define goes to the emulator's built-in OS. Pong gets all eight.
--all-os copies all eight classes into any folder.

compile  Runs JackCompiler.py on out/<Name>/ and checks every .vm file: each command is well
         formed, every call goes to a function that exists (yours or the OS), every function
         ends with return, every goto/if-goto label exists. An OS class you have not written
         yet still holds the empty skeleton bodies, so it fails here with "has no return".

run      After compile, ArrayTest, MemoryTest, MemoryDiag and MathTest run in tools/vmrun.py and the
         RAM cells named in the .tst script are compared with the .cmp file. The other
         tests need the screen or the keyboard; they only get the compile check here, and
         the final test is the VM emulator in the web IDE, which is what the handout asks for.

The supplied files in tests/ are never touched. Output goes to out/.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
OUT = ROOT / "out"
sys.path.insert(0, str(Path(__file__).resolve().parent))

# test folder -> the OS class it is about (Pong tests all of them)
TARGET = {
    "ArrayTest": "Array", "MathTest": "Math", "MemoryTest": "Memory", "StringTest": "String",
    "OutputTest": "Output", "ScreenTest": "Screen", "KeyboardTest": "Keyboard", "SysTest": "Sys",
    "MemoryDiag": "Memory",     # extra test inside tests/MemoryTest/MemoryDiag
    "Pong": None,
}
OS_CLASSES = ["Array", "Keyboard", "Math", "Memory", "Output", "Screen", "String", "Sys"]
HEADLESS = ["ArrayTest", "MemoryTest", "MathTest", "MemoryDiag"]


def test_dir(name):
    return TESTS / "MemoryTest" / "MemoryDiag" if name == "MemoryDiag" else TESTS / name
SEGMENTS = {"constant", "argument", "local", "static", "this", "that", "pointer", "temp"}
ARITH = {"add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"}


def run_compiler(args):
    return subprocess.run([sys.executable, str(ROOT / "JackCompiler.py")] + args,
                          capture_output=True, text=True, cwd=ROOT)


def last_error(proc):
    return (proc.stderr.strip().splitlines() or ["(no error text)"])[-1]


def os_functions():
    names = set()
    for line in (Path(__file__).resolve().parent / "os_functions.txt").read_text().splitlines():
        if line.strip():
            names.add(line.split()[0])
    return names


def vm_problems(folder: Path):
    """Static checks on every .vm file in folder. Returns a list of strings."""
    problems, defined, calls = [], set(), []
    for vm in sorted(folder.glob("*.vm")):
        func, labels, jumps, saw_return = None, set(), [], False
        lines = [ln.split("//")[0].strip() for ln in vm.read_text().splitlines()]
        for no, ln in enumerate(lines, 1):
            if not ln:
                continue
            p = ln.split()
            op = p[0]
            where = f"{vm.name}:{no}"
            if op == "function":
                if func and not saw_return:
                    problems.append(f"{vm.name}: {func} has no return")
                if func:
                    for lab, w in jumps:
                        if lab not in labels:
                            problems.append(f"{w}: jump to unknown label {lab} in {func}")
                if len(p) != 3 or not p[2].isdigit():
                    problems.append(f"{where}: bad function line: {ln}")
                    continue
                func, labels, jumps, saw_return = p[1], set(), [], False
                if not p[1].startswith(vm.stem + "."):
                    problems.append(f"{where}: function {p[1]} is not in class {vm.stem}")
                defined.add(p[1])
            elif func is None:
                problems.append(f"{where}: command before any function: {ln}")
            elif op in ("push", "pop"):
                if len(p) != 3 or p[1] not in SEGMENTS or not p[2].isdigit():
                    problems.append(f"{where}: bad {op}: {ln}")
                elif op == "pop" and p[1] == "constant":
                    problems.append(f"{where}: pop constant")
                elif p[1] == "pointer" and int(p[2]) > 1:
                    problems.append(f"{where}: pointer index must be 0 or 1: {ln}")
                elif p[1] == "temp" and int(p[2]) > 7:
                    problems.append(f"{where}: temp index must be 0 to 7: {ln}")
            elif op in ARITH:
                if len(p) != 1:
                    problems.append(f"{where}: bad command: {ln}")
            elif op == "label":
                labels.add(p[1])
            elif op in ("goto", "if-goto"):
                jumps.append((p[1], where))
            elif op == "call":
                if len(p) != 3 or not p[2].isdigit():
                    problems.append(f"{where}: bad call: {ln}")
                else:
                    calls.append((p[1], where))
            elif op == "return":
                saw_return = True
            else:
                problems.append(f"{where}: unknown command: {ln}")
        if func:
            if not saw_return:
                problems.append(f"{vm.name}: {func} has no return")
            for lab, w in jumps:
                if lab not in labels:
                    problems.append(f"{w}: jump to unknown label {lab} in {func}")
    known = defined | os_functions()
    for name, where in calls:
        if name not in known:
            problems.append(f"{where}: call to {name}, which is neither compiled nor an OS routine")
    return problems


def build_folder(name, all_os):
    """Copy tests/<name>/ and the OS classes it needs into out/<name>/, then compile."""
    src = test_dir(name)
    work = OUT / name
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.is_file():
            shutil.copy(f, work / f.name)
    wanted = OS_CLASSES if (all_os or TARGET[name] is None) else [TARGET[name]]
    for cls in wanted:
        shutil.copy(ROOT / f"{cls}.jack", work / f"{cls}.jack")
    proc = run_compiler([str(work)])
    if proc.returncode != 0:
        return work, f"compiler stopped: {last_error(proc)}"
    missing = [j.stem + ".vm" for j in sorted(work.glob("*.jack")) if not (work / (j.stem + ".vm")).exists()]
    if missing:
        return work, "not written: " + ", ".join(missing)
    return work, None


def test_compile(names, all_os):
    failed = 0
    for name in names or list(TARGET):
        work, err = build_folder(name, all_os)
        if not err:
            probs = vm_problems(work)
            if probs:
                err = probs[0] + (f"  (+{len(probs) - 1} more)" if len(probs) > 1 else "")
        if err:
            failed += 1
            print(f"FAIL  {name}: {err}")
        else:
            vms = list(work.glob("*.vm"))
            print(f"PASS  {name}: {len(vms)} file(s) compiled")
    print("all passed" if not failed else f"{failed} failed")
    return failed


def expected_cells(name):
    """RAM cells and values the .tst output-list names, with the last row of the .cmp file."""
    tst = (test_dir(name) / f"{name}.tst").read_text()
    cells = [int(x) for x in re.findall(r"RAM\[(\d+)\]", tst.split("output-list", 1)[1])]
    rows = [ln for ln in (test_dir(name) / f"{name}.cmp").read_text().splitlines() if ln.strip()]
    # a cell of asterisks in the .cmp file is a "don't care" value
    values = [None if "*" in x else int(x) for x in rows[-1].strip().strip("|").split("|")]
    return cells, values


def run_headless(name, work):
    import vmrun
    cells, values = expected_cells(name)
    m = vmrun.Machine(work, max_steps=5_000_000)
    try:
        m.run()
    except vmrun.VMError as e:
        return f"{e}"
    got = [m.ram[c] for c in cells]
    bad = [f"RAM[{c}] is {g}, expected {v}" for c, g, v in zip(cells, got, values) if v is not None and g != v]
    if bad:
        if name == "MemoryDiag":
            bad.append(f"RAM[17000] = {m.ram[17000]} is the step that failed (see MemoryDiag/README.html)")
        return "; ".join(bad[:4]) + (f" (+{len(bad) - 4} more)" if len(bad) > 4 else "")
    return None


def test_run(names, all_os):
    failed = test_compile(names, all_os)
    if failed:
        print("run skipped: fix compile failures first")
        return failed
    print()
    for name in names or list(TARGET):
        if name not in HEADLESS:
            print(f"SKIP  run {name}: needs the screen or the keyboard; check it in the VM emulator")
            continue
        err = run_headless(name, OUT / name)
        if err:
            failed += 1
            print(f"FAIL  run {name}: {err}")
        else:
            print(f"PASS  run {name}: RAM cells match {name}.cmp")
    print("all passed" if not failed else f"{failed} failed")
    return failed


def main(argv):
    all_os = "--all-os" in argv
    argv = [a for a in argv if a != "--all-os"]
    if not argv or argv[0] not in ("compile", "run"):
        print(__doc__)
        return 2
    mode, names = argv[0], argv[1:]
    for n in names:
        if n not in TARGET:
            print(f"no such test: {n}; choose from {', '.join(TARGET)}")
            return 2
    failed = {"compile": test_compile, "run": test_run}[mode](names, all_os)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
