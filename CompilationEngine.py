"""CompilationEngine: recursive-descent parser that writes the XML parse tree
(Nand to Tetris, Project 10, Stages 2 to 4).

"""
from pathlib import Path

from JackTokenizer import JackTokenizer
from SymbolTable import VAR, SymbolTable
from VMWriter import VMWriter


class CompilationEngine:
    def __init__(
        self,
        tokenizer: JackTokenizer,
        out_path,
        symbols: SymbolTable | None = None,
    ):
        self.tk = tokenizer
        self.writer = None
        if isinstance(out_path, VMWriter):
            self.writer = out_path
            self.out_path = None
        else:
            self.out_path = Path(out_path)
        self.symbols = symbols if symbols is not None else SymbolTable()
        self.class_name = ""
        self.subroutine_kind = ""
        self.label_counter = 0
        self.lines: list[str] = []
        self.depth = 0
        # Position on the first token so the rules above hold for compile_class.
        if self.tk.has_more_tokens():
            self.tk.advance()

    # ---- worked example: output helpers (complete) ---------------------------

    def _open(self, tag: str):
        """Write <tag> on its own line and indent what follows."""
        if self.writer is not None:
            return
        self.lines.append("  " * self.depth + f"<{tag}>")
        self.depth += 1

    def _close(self, tag: str):
        """Unindent and write </tag> on its own line."""
        if self.writer is not None:
            return
        self.depth -= 1
        self.lines.append("  " * self.depth + f"</{tag}>")

    def _advance(self):
        """Advance to the next token."""
        if self.tk.has_more_tokens():
            self.tk.advance()
        else:
            self.tk.kind = None

    def _write_token(self):
        """Write the current XML token and advance, or just advance in VM mode."""
        if self.writer is not None:
            self._advance()
            return

        kind = self.tk.token_type()
        if kind == "keyword":
            text = self.tk.keyword()
        elif kind == "symbol":
            text = self.tk.symbol()
        elif kind == "identifier":
            text = self.tk.identifier()
        elif kind == "integerConstant":
            text = str(self.tk.int_val())
        else:
            text = self.tk.string_val()
        text = JackTokenizer.xml_escape(text)
        self.lines.append("  " * self.depth + f"<{kind}> {text} </{kind}>")
        if self.tk.has_more_tokens():
            self.tk.advance()
        else:
            self.tk.kind = None          # past the last token

    def _write_identifier(self, category=None, usage="used", index=None):
        """Write the current identifier with its symbol information."""
        name = self.tk.identifier()
        if self.writer is not None:
            self._advance()
            return

        if category is None:
            category = self.symbols.kind_of(name)
            if category is None:
                raise ValueError(f"Unknown variable: {name}")

        attrs = f'category="{category}" usage="{usage}"'
        if category in {"static", "field", "arg", "var"}:
            if index is None:
                index = self.symbols.index_of(name)
            attrs = f'category="{category}" index="{index}" usage="{usage}"'

        text = JackTokenizer.xml_escape(name)
        self.lines.append(
            "  " * self.depth
            + f"<identifier {attrs}> {text} </identifier>"
        )
        if self.tk.has_more_tokens():
            self.tk.advance()
        else:
            self.tk.kind = None

    def _write_type(self):
        if self.tk.kind == "identifier":
            self._write_identifier("class", "used")
        else:
            self._write_token()

    def _is(self, text: str) -> bool:
        """True if the current token is a keyword or symbol with this exact text."""
        return self.tk.kind in ("keyword", "symbol") and self.tk.value == text

    def close(self):
        """Write the XML file."""
        if self.writer is None:
            self.out_path.write_text("\n".join(self.lines) + "\n")
        else:
            self.writer.close()

    # ---- worked example: two complete routines -------------------------------

    def compile_class(self):
        """class: 'class' className '{' classVarDec* subroutineDec* '}'"""
        self._open("class")
        self._write_token()                      # 'class'
        if self.writer is not None:
            self.class_name = self.tk.identifier()
            self._advance()
        else:
            self._write_identifier("class", "declared")
        self._write_token()                      # '{'
        while self._is("static") or self._is("field"):
            self.compile_class_var_dec()
        while self._is("constructor") or self._is("function") or self._is("method"):
            self.compile_subroutine()
        self._write_token()                      # '}'
        self._close("class")

    def compile_return(self):
        """returnStatement: 'return' expression? ';'"""
        self._open("returnStatement")
        self._write_token()                      # 'return'
        if self._is(";"):
            if self.writer is not None:
                self.writer.write_push("constant", 0)
                self.writer.write_return()
        else:
            self.compile_expression()
            if self.writer is not None:
                self.writer.write_return()
        self._write_token()                      # ';'
        self._close("returnStatement")

    # ---- Stage 2: yours -------------------------------------------------------

    def compile_class_var_dec(self):
        self._open("classVarDec")
        kind = self.tk.value
        self._write_token()  # static/field
        type_ = self.tk.value
        if self.writer is not None:
            self._advance()
        else:
            self._write_type()

        while True:
            name = self.tk.identifier()
            self.symbols.define(name, type_, kind)
            if self.writer is not None:
                self._advance()
            else:
                self._write_identifier(
                    kind,
                    "declared",
                    self.symbols.index_of(name),
                )
            if not self._is(","):
                break
            self._write_token()

        self._write_token()  # ;
        self._close("classVarDec")

    def compile_subroutine(self):
        self._open("subroutineDec")
        subroutine_kind = self.tk.value
        self.subroutine_kind = subroutine_kind
        self.symbols.start_subroutine(subroutine_kind == "method")

        self._write_token()  # constructor/function/method
        if self.writer is not None:
            self._advance()
            subroutine_name = self.tk.identifier()
            self._advance()
        else:
            self._write_type()
            subroutine_name = self.tk.identifier()
            self._write_identifier("subroutine", "declared")
        self._write_token()  # (
        self.compile_parameter_list()
        self._write_token()  # )
        self.compile_subroutine_body(subroutine_name, subroutine_kind)
        self._close("subroutineDec")

    def compile_parameter_list(self):
        self._open("parameterList")
        while not self._is(")"):
            type_ = self.tk.value
            if self.writer is not None:
                self._advance()
            else:
                self._write_type()

            name = self.tk.identifier()
            self.symbols.define(name, type_, "arg")
            if self.writer is not None:
                self._advance()
            else:
                self._write_identifier(
                    "arg",
                    "declared",
                    self.symbols.index_of(name),
                )
            if self._is(","):
                self._write_token()
        self._close("parameterList")

    def compile_subroutine_body(self, subroutine_name, subroutine_kind):
        self._open("subroutineBody")
        self._write_token()  # {
        while self._is("var"):
            self.compile_var_dec()
        if self.writer is not None:
            self.writer.write_function(
                f"{self.class_name}.{subroutine_name}",
                self.symbols.var_count(VAR),
            )
            if subroutine_kind == "constructor":
                self.writer.write_push(
                    "constant",
                    self.symbols.var_count("field"),
                )
                self.writer.write_call("Memory.alloc", 1)
                self.writer.write_pop("pointer", 0)
            elif subroutine_kind == "method":
                self.writer.write_push("argument", 0)
                self.writer.write_pop("pointer", 0)
        self.compile_statements()
        self._write_token()  # }
        self._close("subroutineBody")

    def compile_var_dec(self):
        self._open("varDec")
        self._write_token()  # var
        type_ = self.tk.value
        if self.writer is not None:
            self._advance()
        else:
            self._write_type()

        while True:
            name = self.tk.identifier()
            self.symbols.define(name, type_, "var")
            if self.writer is not None:
                self._advance()
            else:
                self._write_identifier(
                    "var",
                    "declared",
                    self.symbols.index_of(name),
                )
            if not self._is(","):
                break
            self._write_token()

        self._write_token()  # ;
        self._close("varDec")

    def compile_statements(self):
        self._open("statements")
        while self.tk.kind == "keyword":
            if self._is("let"):
                self.compile_let()
            elif self._is("if"):
                self.compile_if()
            elif self._is("while"):
                self.compile_while()
            elif self._is("do"):
                self.compile_do()
            elif self._is("return"):
                self.compile_return()
            else:
                break
        self._close("statements")

    def compile_let(self):
        self._open("letStatement")
        self._write_token()  # let
        if self.writer is not None:
            name = self.tk.identifier()
            kind = self.symbols.kind_of(name)
            index = self.symbols.index_of(name)
            segment = {
                "static": "static",
                "field": "this",
                "arg": "argument",
                "var": "local",
            }[kind]
            self._advance()
        else:
            self._write_identifier()

        if self._is("["):
            if self.writer is not None:
                self.writer.write_push(segment, index)
            self._write_token()
            self.compile_expression()
            self._write_token()  # ]
            if self.writer is not None:
                self.writer.write_arithmetic("add")

            self._write_token()  # =
            self.compile_expression()
            if self.writer is not None:
                self.writer.write_pop("temp", 0)
                self.writer.write_pop("pointer", 1)
                self.writer.write_push("temp", 0)
                self.writer.write_pop("that", 0)
        else:
            self._write_token()  # =
            self.compile_expression()
            if self.writer is not None:
                self.writer.write_pop(segment, index)
        self._write_token()  # ;
        self._close("letStatement")

    def compile_if(self):
        self._open("ifStatement")
        self._write_token()  # if
        self._write_token()  # (
        self.compile_expression()
        self._write_token()  # )
        if self.writer is not None:
            label = self.label_counter
            self.label_counter += 1
            if_true = f"IF_TRUE{label}"
            if_false = f"IF_FALSE{label}"
            if_end = f"IF_END{label}"
            self.writer.write_if(if_true)
            self.writer.write_goto(if_false)
            self.writer.write_label(if_true)
        self._write_token()  # {
        self.compile_statements()
        self._write_token()  # }

        if self._is("else"):
            if self.writer is not None:
                self.writer.write_goto(if_end)
                self.writer.write_label(if_false)
            self._write_token()
            self._write_token()  # {
            self.compile_statements()
            self._write_token()  # }
            if self.writer is not None:
                self.writer.write_label(if_end)
        elif self.writer is not None:
            self.writer.write_label(if_false)

        self._close("ifStatement")

    def compile_while(self):
        self._open("whileStatement")
        if self.writer is not None:
            label = self.label_counter
            self.label_counter += 1
            while_exp = f"WHILE_EXP{label}"
            while_end = f"WHILE_END{label}"
            self.writer.write_label(while_exp)
        self._write_token()  # while
        self._write_token()  # (
        self.compile_expression()
        self._write_token()  # )
        if self.writer is not None:
            self.writer.write_arithmetic("not")
            self.writer.write_if(while_end)
        self._write_token()  # {
        self.compile_statements()
        self._write_token()  # }
        if self.writer is not None:
            self.writer.write_goto(while_exp)
            self.writer.write_label(while_end)
        self._close("whileStatement")

    def compile_call(self):
        """Compile a subroutine call beginning at its first identifier."""
        name = self.tk.identifier()
        symbol_kind = self.symbols.kind_of(name)
        self._advance()

        if self._is("."):
            self._advance()
            subroutine_name = self.tk.identifier()
            self._advance()

            if symbol_kind is not None:
                segment = {
                    "static": "static",
                    "field": "this",
                    "arg": "argument",
                    "var": "local",
                }[symbol_kind]
                self.writer.write_push(segment, self.symbols.index_of(name))

            self._write_token()  # (
            n_args = self.compile_expression_list()
            self._write_token()  # )

            if symbol_kind is None:
                call_name = f"{name}.{subroutine_name}"
            else:
                call_name = f"{self.symbols.type_of(name)}.{subroutine_name}"
                n_args += 1
        else:
            subroutine_name = name
            if self.subroutine_kind in ("method", "constructor"):
                self.writer.write_push("pointer", 0)
                n_args = 1
            else:
                n_args = 0

            self._write_token()  # (
            n_args += self.compile_expression_list()
            self._write_token()  # )
            call_name = f"{self.class_name}.{subroutine_name}"

        self.writer.write_call(call_name, n_args)

    def compile_do(self):
        self._open("doStatement")
        self._write_token()  # do

        if self.writer is not None:
            self.compile_call()
            self.writer.write_pop("temp", 0)
        else:
            name = self.tk.identifier()
            kind = self.symbols.kind_of(name)
            if self.tk.peek_value() == ".":
                self._write_identifier(kind if kind is not None else "class")
                self._write_token()
                self._write_identifier("subroutine", "used")
            else:
                self._write_identifier("subroutine", "used")

            self._write_token()  # (
            self.compile_expression_list()
            self._write_token()  # )
        self._write_token()  # ;
        self._close("doStatement")

    # ---- Stage 2 stub, Stage 3 real version ------------------------------------

    def compile_expression(self):
        self._open("expression")
        self.compile_term()

        operators = {"+", "-", "*", "/", "&", "|", "<", ">", "="}
        while self.tk.kind == "symbol" and self.tk.value in operators:
            op = self.tk.value
            if self.writer is not None:
                self._advance()
            else:
                self._write_token()
            self.compile_term()
            if self.writer is not None:
                arithmetic = {
                    "+": "add",
                    "-": "sub",
                    "&": "and",
                    "|": "or",
                    "<": "lt",
                    ">": "gt",
                    "=": "eq",
                }
                if op in arithmetic:
                    self.writer.write_arithmetic(arithmetic[op])
                elif op == "*":
                    self.writer.write_call("Math.multiply", 2)
                elif op == "/":
                    self.writer.write_call("Math.divide", 2)
        self._close("expression")

    # ---- Stage 3: yours -------------------------------------------------------

    def compile_term(self):
        self._open("term")

        kind = self.tk.kind
        value = self.tk.value

        if kind == "stringConstant":
            if self.writer is not None:
                text = self.tk.string_val()
                self.writer.write_push("constant", len(text))
                self.writer.write_call("String.new", 1)
                for char in text:
                    self.writer.write_push("constant", ord(char))
                    self.writer.write_call("String.appendChar", 2)
                self._advance()
            else:
                self._write_token()

        elif kind == "integerConstant":
            if self.writer is not None:
                self.writer.write_push("constant", self.tk.int_val())
                self._advance()
            else:
                self._write_token()

        elif kind == "keyword" and value in {"true", "false", "null", "this"}:
            if self.writer is not None:
                if value == "true":
                    self.writer.write_push("constant", 0)
                    self.writer.write_arithmetic("not")
                elif value in {"false", "null"}:
                    self.writer.write_push("constant", 0)
                elif value == "this":
                    self.writer.write_push("pointer", 0)
                self._advance()
            else:
                self._write_token()

        elif kind == "symbol" and value in {"-", "~"}:
            unary = value
            if self.writer is not None:
                self._advance()
            else:
                self._write_token()
            self.compile_term()
            if self.writer is not None:
                self.writer.write_arithmetic("neg" if unary == "-" else "not")

        elif kind == "symbol" and value == "(":
            if self.writer is not None:
                self._advance()
            else:
                self._write_token()
            self.compile_expression()
            self._write_token()  # )

        elif kind == "identifier":
            next_value = self.tk.peek_value()

            if next_value == "[":
                if self.writer is not None:
                    name = self.tk.identifier()
                    kind = self.symbols.kind_of(name)
                    index = self.symbols.index_of(name)
                    segment = {"static": "static", "field": "this", "arg": "argument", "var": "local"}[kind]
                    self.writer.write_push(segment, index)
                    self._advance()
                else:
                    self._write_identifier()
                self._write_token()  # [
                self.compile_expression()
                self._write_token()  # ]
                if self.writer is not None:
                    self.writer.write_arithmetic("add")
                    self.writer.write_pop("pointer", 1)
                    self.writer.write_push("that", 0)

            elif next_value == "(":
                if self.writer is not None:
                    self.compile_call()
                else:
                    self._write_identifier("subroutine", "used")
                    self._write_token()  # (
                    self.compile_expression_list()
                    self._write_token()  # )

            elif next_value == ".":
                if self.writer is not None:
                    self.compile_call()
                else:
                    name = self.tk.identifier()
                    symbol_kind = self.symbols.kind_of(name)
                    self._write_identifier(
                        symbol_kind if symbol_kind is not None else "class",
                        "used",
                    )
                    self._write_token()  # .
                    self._write_identifier("subroutine", "used")
                    self._write_token()  # (
                    self.compile_expression_list()
                    self._write_token()  # )

            else:
                if self.writer is not None:
                    name = self.tk.identifier()
                    kind = self.symbols.kind_of(name)
                    index = self.symbols.index_of(name)
                    segment = {
                        "static": "static",
                        "field": "this",
                        "arg": "argument",
                        "var": "local",
                    }[kind]
                    self.writer.write_push(segment, index)
                    self._advance()
                else:
                    self._write_identifier()

        else:
            self._write_token()

        self._close("term")

    def compile_expression_list(self):
        self._open("expressionList")
        count = 0
        if not self._is(")"):
            self.compile_expression()
            count += 1
            while self._is(","):
                self._write_token()
                self.compile_expression()
                count += 1
        self._close("expressionList")
        return count
