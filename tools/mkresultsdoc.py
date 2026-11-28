#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["python-docx"]
# ///
"""Build the CPSC5020 Project 12 results document template (same layout as Projects 8 to 11)."""
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

GREY = RGBColor(0x6B, 0x72, 0x80)
INK = RGBColor(0x1A, 0x1A, 0x1A)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = Inches(1)
sec.top_margin = sec.bottom_margin = Inches(0.75)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.font.color.rgb = INK
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
h1 = doc.styles["Heading 1"]
h1.font.name = "Calibri"
h1.font.size = Pt(14)
h1.font.bold = True
h1.font.color.rgb = GREY
h1.paragraph_format.space_before = Pt(0)
h1.paragraph_format.space_after = Pt(3)


def para(text="", size=None, bold=False, color=None, mono=False, before=0, after=3, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if align:
        p.alignment = align
    if text:
        add_run(p, text, size, bold, color, mono)
    return p


def add_run(p, text, size=None, bold=False, color=None, mono=False):
    r = p.add_run(text)
    r.bold = bold or None
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    if mono:
        r.font.name = "Consolas"
        r._r.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
        r._r.rPr.rFonts.set(qn("w:cs"), "Consolas")
    return r


def label(text):
    return para(text.upper(), size=9, bold=True, color=GREY, before=6, after=3)


def code(lines):
    for line in lines:
        para(line, size=10, mono=True, after=1)


def command_grid(lines, columns=3):
    """Numbered commands, filled down each column, no borders."""
    per = -(-len(lines) // columns)
    t = doc.add_table(rows=per, cols=columns)
    t.autofit = False
    widths = (2.6, 2.0, 1.9)
    for c, w in enumerate(widths[:columns]):
        t.columns[c].width = Inches(w)
    for row in t.rows:
        for c, w in enumerate(widths[:columns]):
            row.cells[c].width = Inches(w)
    for i, line in enumerate(lines):
        col, row = divmod(i, per)
        cell = t.rows[row].cells[col]
        cell.paragraphs[0].paragraph_format.space_after = Pt(1)
        add_run(cell.paragraphs[0], f"{i + 1:>2}. ", size=10, color=GREY, mono=True)
        add_run(cell.paragraphs[0], line, size=10, mono=True)


def page_break():
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)


def screenshot_box(height_twips=4600):
    t = doc.add_table(rows=1, cols=1)
    tblPr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "dashed")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "BFC7C9")
        borders.append(e)
    tblPr.append(borders)
    row = t.rows[0]
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(height_twips))
    trPr.append(h)
    cell = row.cells[0]
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F2F4F5")
    tcPr.append(shd)
    mar = OxmlElement("w:tcMar")
    for side, w in (("top", 350), ("left", 200), ("bottom", 350), ("right", 200)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(w))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tcPr.append(mar)
    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    return t


def results_table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "BFC7C9")
        borders.append(e)
    t._tbl.tblPr.append(borders)
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Inches(widths[i])
        c.paragraphs[0].text = ""
        add_run(c.paragraphs[0], htxt, size=10, bold=True)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "F2F4F5")
        c._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, txt in enumerate(row):
            cells[i].width = Inches(widths[i])
            cells[i].paragraphs[0].text = ""
            add_run(cells[i].paragraphs[0], txt, size=10)


def screen_page(n, title, intro, typed, expect, tip, caption):
    h = doc.add_paragraph(style="Heading 1")
    h.paragraph_format.page_break_before = True
    add_run(h, f"{n}. ", color=GREY)
    add_run(h, title, color=GREY)
    para(intro, size=10, color=GREY, after=10)
    label("Commands to type")
    code(typed)
    label("Expected on screen")
    para(expect, size=10.5, after=3)
    para("Tip: " + tip, size=10, bold=True, color=GREY, before=4, after=3)
    label("Screenshot")
    para(caption, size=10.5, after=4)
    screenshot_box()


def compare_page(n, title, intro, command, files, tip):
    """One page: the command, then one screenshot box per file compared."""
    h = doc.add_paragraph(style="Heading 1")
    h.paragraph_format.page_break_before = True
    add_run(h, f"{n}. ", color=GREY)
    add_run(h, title, color=GREY)
    para(intro, size=10, color=GREY, after=8)
    label("Command")
    code([command])
    para("Tip: " + tip, size=10, bold=True, color=GREY, before=4, after=3)
    for f in files:
        label(f"Comparison: {f}")
        para(f"Screenshot of the TextComparer result (or runtests.py PASS line) for {f}.", size=10, after=3)
        screenshot_box(1900)


# ---- Front page -----------------------------------------------------------
para("CPSC 5020 · COMPUTING SYSTEMS", size=9, bold=True, color=GREY, after=2)
para("Project 12: Operating System", size=22, bold=True, after=2)
para("Test evidence for the eight classes of the Jack OS, written in Jack", color=GREY, after=12)
for k, v in (
    ("Name: ", "Paul Jorgensen"),
    ("Date: ", "(fill in on submission)"),
    ("Written in: ", "Jack (Array, Keyboard, Math, Memory, Output, Screen, String, Sys), compiled with my own Project 11 compiler (JackCompiler.py, run with uv)"),
    ("Checked with: ", "tools/runtests.py and tools/vmrun.py for quick checks; the VM emulator in the Nand2Tetris web IDE for the final test of each class"),
):
    p = para(after=3)
    add_run(p, k, bold=True)
    add_run(p, v)

para("HOW TO USE THIS DOCUMENT", size=9, bold=True, color=GREY, before=10, after=3)
for text in (
    "Pages 1 to 3 are the three classes tested by compare files: Array, Math and Memory. Pages 4 to 8 are String, Output, Screen, Keyboard and Sys. Page 9 is Pong on the complete OS.",
    "For each test: build the folder (uv run tools/runtests.py compile <Test>), load it into the VM emulator, run it, take a screenshot, click that test's grey box, and paste.",
    "Each test folder out/<Test> holds only the OS class under test, so every other OS call goes to the emulator's built-in OS. Pong's folder holds all eight classes.",
    "What is turned in: the eight .jack files, zipped (tools/package.sh builds it). Check Canvas for any submission note beyond the project handout.",
):
    para(text, size=10.5, after=4)


def test_page(n, title, intro, command, steps, expect, tip, caption, height=4600):
    h = doc.add_paragraph(style="Heading 1")
    h.paragraph_format.page_break_before = True
    add_run(h, f"{n}. ", color=GREY)
    add_run(h, title, color=GREY)
    para(intro, size=10, color=GREY, after=8)
    label("Build")
    code([command])
    label("In the VM emulator")
    code([f"{i + 1}. {s}" for i, s in enumerate(steps)])
    label("Expected")
    para(expect, size=10.5, after=3)
    para("Tip: " + tip, size=10, bold=True, color=GREY, before=4, after=3)
    label("Screenshot")
    para(caption, size=10.5, after=4)
    screenshot_box(height)


test_page(1, "ArrayTest", "Array.new and Array.dispose, on top of Memory.alloc.",
          "uv run tools/runtests.py run ArrayTest",
          ["Load out/ArrayTest/ArrayTest.tst", "Run the script to the end", "Read the comparison result"],
          "The comparison ends successfully. RAM[8000..8003] hold 222, 122, 100, 10.",
          "Load the .tst script, not just the folder. The script loads the .vm files itself.",
          "Screenshot of the VM emulator after the comparison, with the success message visible.")
test_page(2, "MathTest", "Multiply, divide, sqrt, min, max and abs.",
          "uv run tools/runtests.py run MathTest",
          ["Load out/MathTest/MathTest.tst", "Run the script to the end", "Read the comparison result"],
          "The comparison ends successfully. RAM[8000..8013] hold 6, -180, -18000, -18000, 0, 3, -3000, 0, 3, 181, 123, 123, 27, 32767.",
          "sqrt(32767) = 181 and 32766 / (-32767) = 0 test overflow handling.",
          "Screenshot of the VM emulator after the comparison, with the success message visible.")
test_page(3, "MemoryTest", "Memory.peek, poke, alloc and deAlloc, with blocks that must not overlap.",
          "uv run tools/runtests.py run MemoryTest MemoryDiag",
          ["Load out/MemoryTest/MemoryTest.tst", "Run the script to the end", "Read the comparison result",
           "Optional: load out/MemoryDiag/MemoryDiag.tst and run it (some screen pixels set at the end is normal)"],
          "The comparison ends successfully. RAM[8000..8005] hold 333, 334, 222, 122, 100, 10.",
          "A wrong value in RAM[8003..8005] means two blocks share an address; see tests/MemoryTest/README.txt.",
          "Screenshot of the VM emulator after the comparison, with the success message visible.")
test_page(4, "StringTest", "String.new (including capacity 0), appendChar, setInt, intValue, setCharAt, eraseLastChar and the three constants.",
          "uv run tools/runtests.py compile StringTest",
          ["Load the folder out/StringTest", "Select No animation", "Run"],
          "The lines new,appendChar: abcde / setInt: 12345 / setInt: -32767 / length: 5 / charAt[2]: 99 / setCharAt(2,'-'): ab-de / eraseLastChar: ab-d / intValue: 456 / intValue: -32123 / backSpace: 129 / doubleQuote: 34 / newLine: 128.",
          "Compare with tests/StringTest/StringTestOutput.gif line by line.",
          "Screenshot of the emulator screen with all twelve lines.")
test_page(5, "OutputTest", "moveCursor, printChar, printString, printInt, println and backSpace.",
          "uv run tools/runtests.py compile OutputTest",
          ["Load the folder out/OutputTest", "Select No animation", "Run"],
          "Characters in the corners, then digits, letters and punctuation, then -12345 with a backspace and 6789.",
          "Compare with tests/OutputTest/OutputTestOutput.gif.",
          "Screenshot of the emulator screen.")
test_page(6, "ScreenTest", "drawLine, drawRectangle, drawCircle and setColor.",
          "uv run tools/runtests.py compile ScreenTest",
          ["Load the folder out/ScreenTest", "Select No animation", "Run"],
          "A house with a door, window and handle, and a sun with eight rays.",
          "Compare with tests/ScreenTest/ScreenTestOutput.gif. The door and window are white rectangles on the black house.",
          "Screenshot of the emulator screen.")
test_page(7, "KeyboardTest", "keyPressed, readChar, readLine and readInt.",
          "uv run tools/runtests.py compile KeyboardTest",
          ["Load the folder out/KeyboardTest", "Select No animation, click the screen pane", "Run, and answer each prompt: space, 3, JACK, -32123"],
          "Each prompt prints ok; the program ends with Test completed successfully.",
          "Try a backspace during readLine and readInt to show it is handled.",
          "Screenshot of the emulator screen at the end of the test. Compare with tests/KeyboardTest/KeyboardTestOutput.png.")
test_page(8, "SysTest", "Sys.wait, and the Sys.init that starts every program.",
          "uv run tools/runtests.py compile SysTest",
          ["Load the folder out/SysTest", "Select No animation", "Run, press a key and release it", "Time the gap between the release and the second message"],
          "The message Time is up. Make sure that 2 seconds elapsed. about two seconds after the key is released.",
          "A stopwatch on a phone is enough.",
          "Screenshot of the emulator screen with the second message, and the measured time noted below it.")
test_page(9, "Pong", "The complete test: all eight OS classes, with the Project 11 Pong compiled by my compiler.",
          "uv run tools/runtests.py compile Pong",
          ["Load the folder out/Pong", "Select No animation, set the speed slider as needed", "Run, click the screen pane",
           "Move the bat with the left and right arrow keys; score at least two points"],
          "A bouncing ball, a bat, a score, and Game Over when the ball reaches the floor.",
          "Pong draws a lot of rectangles; if it runs very slowly, revisit drawRectangle.",
          "Screenshot of the game with a nonzero score.")

# ---- Results table --------------------------------------------------------
h = doc.add_paragraph(style="Heading 1")
h.paragraph_format.page_break_before = True
add_run(h, "Test results", color=GREY)
para("Fill in after the final run. Result is Pass or Fail, with a note for any fail.", size=10, color=GREY, after=10)
results_table(
    ["Test", "Expected", "Result", "Notes"],
    [
        ("ArrayTest", "Comparison succeeds", "", ""),
        ("MathTest", "Comparison succeeds", "", ""),
        ("MemoryTest", "Comparison succeeds", "", ""),
        ("MemoryDiag (optional)", "Comparison succeeds", "", ""),
        ("StringTest", "Output matches StringTestOutput.gif", "", ""),
        ("OutputTest", "Output matches OutputTestOutput.gif", "", ""),
        ("ScreenTest", "Picture matches ScreenTestOutput.gif", "", ""),
        ("KeyboardTest", "Test completed successfully", "", ""),
        ("SysTest", "Message after about 2 seconds", "", ""),
        ("Pong", "Plays on the full OS; score shown; Game Over", "", ""),
    ],
    [1.6, 2.7, 0.8, 1.4],
)
para("NOTES", size=9, bold=True, color=GREY, before=12, after=3)
para("(Add observations here: design choices such as the free-list scheme and the Sys.wait constant, and anything the grader should know.)", size=10.5, color=GREY)

out = sys.argv[1] if len(sys.argv) > 1 else "CPSC5020 Project 12 Test Results.docx"
doc.save(out)
print("saved", out)
