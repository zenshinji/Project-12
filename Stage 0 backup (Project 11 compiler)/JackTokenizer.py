"""JackTokenizer: breaks a .jack file into tokens (Nand to Tetris, Project 10, Stage 1).
"""
from pathlib import Path

KEYWORDS = {
    "class", "constructor", "function", "method", "field", "static", "var",
    "int", "char", "boolean", "void", "true", "false", "null", "this",
    "let", "do", "if", "else", "while", "return",
}
SYMBOLS = set("{}()[].,;+-*/&|<>=~")

XML_ESCAPES = {"<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;"}


class JackTokenizer:
    def __init__(self, path):
        """Read the whole file. self.pos is the index of the next unread character."""
        self.src = Path(path).read_text()
        self.pos = 0
        self.kind = None      # token type of the current token, set by advance()
        self.value = None     # text of the current token, set by advance()

    # ---- worked example: complete --------------------------------------------

    def _skip_blank(self):
        """Move self.pos past white space and comments.

        Comments only occur between tokens, never inside a string constant,
        because advance() reads a string constant in one piece. That is why
        this runs before each token and not on the whole file up front.
        """
        n = len(self.src)
        while self.pos < n:
            c = self.src[self.pos]
            if c.isspace():
                self.pos += 1
            elif self.src.startswith("//", self.pos):
                end = self.src.find("\n", self.pos)
                self.pos = n if end == -1 else end + 1
            elif self.src.startswith("/*", self.pos):
                end = self.src.find("*/", self.pos + 2)
                self.pos = n if end == -1 else end + 2
            else:
                return

    def has_more_tokens(self) -> bool:
        """True if at least one token is left. Skips blanks first, so the answer is exact."""
        self._skip_blank()
        return self.pos < len(self.src)

    def symbol(self) -> str:
        """The current symbol. Only valid when token_type() is 'symbol'."""
        return self.value

    @staticmethod
    def xml_escape(text: str) -> str:
        """&lt; &gt; &quot; &amp; for the four symbols XML reserves."""
        return "".join(XML_ESCAPES.get(ch, ch) for ch in text)

    # ---- yours ---------------------------------------------------------------

    def advance(self):
        self._skip_blank()
        start = self.pos
        c = self.src[start]

        if c == '"':
            end = self.src.index('"', start + 1)
            self.kind = "stringConstant"
            self.value = self.src[start + 1:end]
            self.pos = end + 1

        elif c.isdigit():
            end = start
            while end < len(self.src) and self.src[end].isdigit():
                end += 1
            self.kind = "integerConstant"
            self.value = self.src[start:end]
            self.pos = end

        elif c in SYMBOLS:
            self.kind = "symbol"
            self.value = c
            self.pos = start + 1

        else:
            end = start
            while (
                    end < len(self.src)
                    and (self.src[end].isalnum() or self.src[end] == "_")
            ):
                end += 1

            word = self.src[start:end]
            self.kind = "keyword" if word in KEYWORDS else "identifier"
            self.value = word
            self.pos = end

    def token_type(self) -> str:
        return self.kind

    def keyword(self) -> str:
        return self.value

    def identifier(self) -> str:
        return self.value

    def int_val(self) -> int:
        return int(self.value)

    def string_val(self) -> str:
        return self.value

    def peek_value(self):
        saved = self.pos, self.kind, self.value

        if self.has_more_tokens():
            self.advance()
            value = self.value
        else:
            value = None

        self.pos, self.kind, self.value = saved
        return value
