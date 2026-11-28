#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""JackCompiler: the driver for the Jack compiler (Nand to Tetris, Project 11).

Usage:
    uv run JackCompiler.py source           writes Xxx.vm   (Stage 2: code generation)
    uv run JackCompiler.py --xml source     writes Xxx.xml  (Stage 1: analyzer with symbol info)

source is a file Xxx.jack or a folder holding one or more .jack files. If it
is a folder, every .jack file in it is compiled, one at a time. Each output
file goes next to its input file.

This file is complete. It replaces JackAnalyzer.py from Project 10. The two
modes call CompilationEngine in two different ways, marked below. In Stage 2
you change CompilationEngine.__init__ to take a VMWriter and a SymbolTable and
delete the XML mode, or keep both; the driver already shows both calls.
"""
import sys
from pathlib import Path

from CompilationEngine import CompilationEngine
from JackTokenizer import JackTokenizer
from SymbolTable import SymbolTable
from VMWriter import VMWriter


def jack_files(source: Path) -> list[Path]:
    """The .jack files named by source: itself if a file, else the folder's .jack files."""
    if source.is_dir():
        return sorted(source.glob("*.jack"))
    if source.suffix == ".jack" and source.is_file():
        return [source]
    raise SystemExit(f"JackCompiler: {source} is not a .jack file or a folder")


def write_xml(src: Path) -> Path:
    """Stage 1 mode: the Project 10 call, unchanged. The engine writes Xxx.xml itself."""
    out = src.with_suffix(".xml")
    engine = CompilationEngine(JackTokenizer(src), out)
    engine.compile_class()
    engine.close()
    return out


def write_vm(src: Path) -> Path:
    """Stage 2 mode: the engine gets a VMWriter and a SymbolTable and emits VM code.

    Until you change CompilationEngine.__init__ to accept these two arguments,
    this call stops with a TypeError. That is expected.
    """
    out = src.with_suffix(".vm")
    writer = VMWriter(out)
    engine = CompilationEngine(JackTokenizer(src), writer, SymbolTable())
    engine.compile_class()
    writer.close()
    return out


def main(argv: list[str]) -> int:
    xml_mode = "--xml" in argv
    args = [a for a in argv if a != "--xml"]
    if len(args) != 1:
        print(__doc__)
        return 2
    for src in jack_files(Path(args[0])):
        out = write_xml(src) if xml_mode else write_vm(src)
        print(f"{src} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
