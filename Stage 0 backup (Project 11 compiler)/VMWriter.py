"""VMWriter: writes VM commands to a .vm file (Nand to Tetris, Project 11).

This file is complete. It is the worked example for how a module turns calls
into output lines: the compiler never builds a VM string itself, it asks the
VMWriter. Read it before you write the code generator.
"""
from pathlib import Path

SEGMENTS = {"constant", "argument", "local", "static", "this", "that", "pointer", "temp"}
ARITHMETIC = {"add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"}


class VMWriter:
    def __init__(self, out_path):
        """Collect lines in memory; close() writes the file."""
        self.out_path = Path(out_path)
        self.lines: list[str] = []

    def write_push(self, segment: str, index: int):
        """push segment index. segment is one of SEGMENTS."""
        assert segment in SEGMENTS, f"bad segment {segment!r}"
        self.lines.append(f"push {segment} {index}")

    def write_pop(self, segment: str, index: int):
        """pop segment index. There is no pop constant."""
        assert segment in SEGMENTS and segment != "constant", f"bad segment {segment!r}"
        self.lines.append(f"pop {segment} {index}")

    def write_arithmetic(self, command: str):
        """add sub neg eq gt lt and or not."""
        assert command in ARITHMETIC, f"bad command {command!r}"
        self.lines.append(command)

    def write_label(self, label: str):
        self.lines.append(f"label {label}")

    def write_goto(self, label: str):
        self.lines.append(f"goto {label}")

    def write_if(self, label: str):
        """if-goto: pops the stack and jumps if the value is not zero."""
        self.lines.append(f"if-goto {label}")

    def write_call(self, name: str, n_args: int):
        """call Class.subroutine nArgs. For a method call n_args counts the object."""
        self.lines.append(f"call {name} {n_args}")

    def write_function(self, name: str, n_locals: int):
        self.lines.append(f"function {name} {n_locals}")

    def write_return(self):
        self.lines.append("return")

    def close(self):
        """Write the .vm file."""
        self.out_path.write_text("\n".join(self.lines) + "\n")
