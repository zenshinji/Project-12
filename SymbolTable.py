"""SymbolTable: remembers what every variable name means (Nand to Tetris, Project 11, Stage 1).

Two scopes, as the handout describes:
  - class scope:      static and field variables, one table per class
  - subroutine scope: arg and var (local) variables, one table per subroutine

A name is looked up in the subroutine scope first, then in the class scope. A
subroutine variable with the same name as a field hides the field.

Each kind has its own running index, starting at 0:
    static 0, 1, 2 ...   field 0, 1, 2 ...   arg 0, 1, 2 ...   var 0, 1, 2 ...
In a method, argument 0 is the object (this), so the first declared parameter
of a method gets index 1. start_subroutine takes care of that for you.

The kinds are the strings STATIC, FIELD, ARG and VAR below. The code generator
maps them to VM segments: static -> static, field -> this, arg -> argument,
var -> local. Do not put that mapping in this module.
"""

STATIC, FIELD, ARG, VAR = "static", "field", "arg", "var"


class SymbolTable:
    def __init__(self):
        """A new table has an empty class scope and an empty subroutine scope."""
        self.class_scope: dict[str, tuple[str, str, int]] = {}   # name -> (type, kind, index)
        self.sub_scope: dict[str, tuple[str, str, int]] = {}
        self.counts = {STATIC: 0, FIELD: 0, ARG: 0, VAR: 0}

    def start_subroutine(self, is_method: bool = False):
        """Forget the previous subroutine's arg and var names and restart their indexes.

        A method gets an implicit first argument, the object, so ARG starts at 1
        for a method and at 0 for a function or constructor. Nothing is added to
        the table for it: 'this' is never looked up by name.
        """
        self.sub_scope = {}
        self.counts[ARG] = 1 if is_method else 0
        self.counts[VAR] = 0

    def var_count(self, kind: str) -> int:
        """How many variables of this kind are defined so far in the current scope.

        This is the number the compiler needs for 'function Name nLocals' (kind VAR)
        and for the size to allocate in a constructor (kind FIELD).
        """
        return self.counts[kind]

    def define(self, name: str, type_: str, kind: str):
        """Add a variable to the table and give it the next index for its kind.

        STATIC and FIELD go in the class scope. ARG and VAR go in the subroutine scope.
        """
        index = self.counts[kind]

        if kind in (STATIC, FIELD):
            scope = self.class_scope
        elif kind in (ARG, VAR):
            scope = self.sub_scope
        else:
            raise ValueError(f"Unknown symbol kind: {kind}")

        scope[name] = (type_, kind, index)
        self.counts[kind] += 1

    def _find(self, name: str):
        """The (type, kind, index) entry for name, or None. Subroutine scope first, then class scope."""
        if name in self.sub_scope:
            return self.sub_scope[name]
        if name in self.class_scope:
            return self.class_scope[name]
        return None

    def kind_of(self, name: str):
        """STATIC, FIELD, ARG or VAR; or None if the name is not a variable.

        None is how the compiler tells a variable from a class name or a subroutine
        name when it sees `Foo.bar(...)`: if kind_of('Foo') is None, Foo is a class.
        """
        entry = self._find(name)
        return entry[1] if entry is not None else None

    def type_of(self, name: str):
        """The declared type: 'int', 'char', 'boolean' or a class name."""
        entry = self._find(name)
        return entry[0] if entry is not None else None

    def index_of(self, name: str):
        """The running index of the variable within its kind."""
        entry = self._find(name)
        return entry[2] if entry is not None else None
