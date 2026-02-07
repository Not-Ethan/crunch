# SlopScript Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a token-optimized programming language that transpiles to Python, with a web demo showing token savings.

**Architecture:** Lark parser reads SlopScript source → transformer converts to AST dataclasses → emitter generates Python code. Separate token counter using tiktoken compares input/output.

**Tech Stack:** Python 3.11+, Lark (parsing), tiktoken (token counting), FastAPI (web demo)

---

## Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `slopscript/__init__.py`

**Step 1: Create pyproject.toml**

```toml
[project]
name = "slopscript"
version = "0.1.0"
description = "Token-optimized language for LLMs"
requires-python = ">=3.11"
dependencies = [
    "lark>=1.1.9",
    "tiktoken>=0.5.0",
    "fastapi>=0.109.0",
    "uvicorn>=0.27.0",
]

[project.optional-dependencies]
dev = ["pytest>=8.0.0"]

[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"
```

**Step 2: Create package init**

```python
"""SlopScript - Token-optimized language for LLMs."""
```

**Step 3: Install dependencies**

Run: `pip install -e ".[dev]"`
Expected: Successfully installed slopscript and dependencies

**Step 4: Commit**

```bash
git add pyproject.toml slopscript/__init__.py
git commit -m "chore: project setup with dependencies"
```

---

## Task 2: AST Node Definitions

**Files:**
- Create: `slopscript/ast_nodes.py`
- Create: `tests/test_ast.py`

**Step 1: Write test for AST nodes**

```python
"""Test AST node definitions."""
from slopscript.ast_nodes import (
    Program, Function, If, While, For, Return,
    BinOp, UnaryOp, Call, Assign, Var, Literal,
    Print, Input, Length, IntCast, StrCast, ListLiteral, Index
)


def test_function_node():
    node = Function(name="add", params=["x", "y"], body=[])
    assert node.name == "add"
    assert node.params == ["x", "y"]


def test_binary_op():
    left = Literal(value=1)
    right = Literal(value=2)
    node = BinOp(op="+", left=left, right=right)
    assert node.op == "+"


def test_program_contains_statements():
    func = Function(name="main", params=[], body=[])
    prog = Program(statements=[func])
    assert len(prog.statements) == 1
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_ast.py -v`
Expected: FAIL with ModuleNotFoundError

**Step 3: Implement AST nodes**

```python
"""AST node definitions for SlopScript."""
from dataclasses import dataclass
from typing import Any


@dataclass
class Program:
    statements: list


@dataclass
class Function:
    name: str
    params: list[str]
    body: list


@dataclass
class If:
    condition: Any
    then_body: list
    elifs: list  # list of (condition, body) tuples
    else_body: list | None


@dataclass
class While:
    condition: Any
    body: list


@dataclass
class For:
    var: str
    iterable: Any  # range or list expression
    body: list


@dataclass
class Return:
    value: Any


@dataclass
class BinOp:
    op: str
    left: Any
    right: Any


@dataclass
class UnaryOp:
    op: str
    operand: Any


@dataclass
class Call:
    name: str
    args: list


@dataclass
class Assign:
    target: str
    value: Any
    op: str = "="  # supports +=, -=


@dataclass
class Var:
    name: str


@dataclass
class Literal:
    value: Any  # int, float, str, bool, None


@dataclass
class ListLiteral:
    elements: list


@dataclass
class Index:
    obj: Any
    index: Any


@dataclass
class Print:
    value: Any


@dataclass
class Input:
    prompt: Any


@dataclass
class Length:
    obj: Any


@dataclass
class IntCast:
    value: Any


@dataclass
class StrCast:
    value: Any


@dataclass
class Range:
    start: Any
    end: Any
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_ast.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add slopscript/ast_nodes.py tests/test_ast.py
git commit -m "feat: add AST node definitions"
```

---

## Task 3: Lark Grammar

**Files:**
- Create: `slopscript/grammar.lark`
- Create: `slopscript/parser.py`
- Create: `tests/test_parser.py`

**Step 1: Write parser test**

```python
"""Test parser."""
from slopscript.parser import parse


def test_parse_assignment():
    tree = parse("x=5")
    assert tree is not None


def test_parse_function():
    tree = parse("foo():\n  ^1")
    assert tree is not None


def test_parse_if():
    tree = parse("? x>5:\n  >x")
    assert tree is not None


def test_parse_while():
    tree = parse("@ x<10:\n  x=x+1")
    assert tree is not None


def test_parse_for_range():
    tree = parse("# i 10:\n  >i")
    assert tree is not None
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_parser.py -v`
Expected: FAIL with ModuleNotFoundError

**Step 3: Create grammar file**

```lark
// SlopScript Grammar

start: (_NL* statement)*

?statement: function_def
          | if_stmt
          | while_stmt
          | for_stmt
          | return_stmt
          | print_stmt
          | assign_stmt
          | expr_stmt

function_def: NAME "(" params? ")" ":" block

params: NAME ("," NAME)*

block: _NL _INDENT statement+ _DEDENT

if_stmt: "?" expr ":" block elif_clause* else_clause?
elif_clause: "|?" expr ":" block
else_clause: "|:" block

while_stmt: "@" expr ":" block

for_stmt: "#" NAME for_iter ":" block
for_iter: NUMBER                    -> for_range_end
        | NUMBER ".." NUMBER        -> for_range_start_end
        | expr                      -> for_each

return_stmt: "^" expr? _NL

print_stmt: ">" expr _NL

assign_stmt: NAME ASSIGN_OP expr _NL

expr_stmt: expr _NL

?expr: or_expr

?or_expr: and_expr ("|" and_expr)*

?and_expr: not_expr ("&" not_expr)*

?not_expr: "!" not_expr -> not_op
         | comparison

?comparison: arith_expr (COMP_OP arith_expr)*

?arith_expr: term (("+"|"-") term)*

?term: factor (("*"|"/"|"%") factor)*

?factor: ("+" | "-") factor -> unary
       | power

?power: atom ("**" factor)?

?atom: "(" expr ")"
     | input_expr
     | length_expr
     | int_cast
     | str_cast
     | list_literal
     | call
     | index_expr
     | NAME             -> var
     | NUMBER           -> number
     | FLOAT            -> float_num
     | STRING           -> string
     | "T"              -> true
     | "F"              -> false
     | "N"              -> none

input_expr: "<" expr

length_expr: "#" atom

int_cast: "%" atom

str_cast: "$" atom

list_literal: "[" (expr ("," expr)*)? "]"

call: NAME "(" args? ")"

args: expr ("," expr)*

index_expr: atom "[" expr "]"

ASSIGN_OP: "=" | "+=" | "-="
COMP_OP: "==" | "!=" | "<=" | ">=" | "<" | ">"

COMMENT: ";" /[^\n]/*

STRING: /"[^"]*"/

FLOAT.2: /\d+\.\d+/
NUMBER: /\d+/

%import common.CNAME -> NAME
%import common.WS_INLINE

%declare _INDENT _DEDENT

%ignore WS_INLINE
%ignore COMMENT
%ignore /[\t \f]+/ _NL
_NL: /(\r?\n[\t ]*)+/
```

**Step 4: Create parser module**

```python
"""SlopScript parser using Lark."""
from pathlib import Path
from lark import Lark
from lark.indenter import Indenter


class SlopIndenter(Indenter):
    NL_type = "_NL"
    OPEN_PAREN_types = ["LPAR", "LSQB"]
    CLOSE_PAREN_types = ["RPAR", "RSQB"]
    INDENT_type = "_INDENT"
    DEDENT_type = "_DEDENT"
    tab_len = 2


_grammar_path = Path(__file__).parent / "grammar.lark"
_parser = Lark(
    _grammar_path.read_text(),
    parser="lalr",
    postlex=SlopIndenter(),
)


def parse(source: str):
    """Parse SlopScript source code and return parse tree."""
    # Ensure trailing newline
    if not source.endswith("\n"):
        source += "\n"
    return _parser.parse(source)
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/test_parser.py -v`
Expected: PASS (may need grammar tweaks)

**Step 6: Commit**

```bash
git add slopscript/grammar.lark slopscript/parser.py tests/test_parser.py
git commit -m "feat: add Lark grammar and parser"
```

---

## Task 4: Transformer (Parse Tree → AST)

**Files:**
- Create: `slopscript/transformer.py`
- Create: `tests/test_transformer.py`

**Step 1: Write transformer test**

```python
"""Test transformer."""
from slopscript.parser import parse
from slopscript.transformer import transform
from slopscript.ast_nodes import Program, Assign, Literal, Function, Return


def test_transform_assignment():
    tree = parse("x=5")
    ast = transform(tree)
    assert isinstance(ast, Program)
    assert len(ast.statements) == 1
    stmt = ast.statements[0]
    assert isinstance(stmt, Assign)
    assert stmt.target == "x"
    assert isinstance(stmt.value, Literal)
    assert stmt.value.value == 5


def test_transform_function():
    tree = parse("foo():\n  ^42")
    ast = transform(tree)
    assert isinstance(ast, Program)
    func = ast.statements[0]
    assert isinstance(func, Function)
    assert func.name == "foo"
    assert len(func.body) == 1
    assert isinstance(func.body[0], Return)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_transformer.py -v`
Expected: FAIL with ModuleNotFoundError

**Step 3: Implement transformer**

```python
"""Transform Lark parse tree to AST nodes."""
from lark import Transformer as LarkTransformer, v_args
from slopscript.ast_nodes import (
    Program, Function, If, While, For, Return,
    BinOp, UnaryOp, Call, Assign, Var, Literal,
    Print, Input, Length, IntCast, StrCast, ListLiteral, Index, Range
)


class SlopTransformer(LarkTransformer):

    def start(self, items):
        return Program(statements=list(items))

    def function_def(self, items):
        if len(items) == 3:
            name, params, body = items
        else:
            name, body = items
            params = []
        return Function(name=str(name), params=params, body=list(body))

    def params(self, items):
        return [str(p) for p in items]

    def block(self, items):
        return list(items)

    def if_stmt(self, items):
        condition = items[0]
        then_body = list(items[1])
        elifs = []
        else_body = None
        for item in items[2:]:
            if isinstance(item, tuple) and item[0] == "elif":
                elifs.append((item[1], item[2]))
            elif isinstance(item, tuple) and item[0] == "else":
                else_body = item[1]
        return If(condition=condition, then_body=then_body, elifs=elifs, else_body=else_body)

    def elif_clause(self, items):
        return ("elif", items[0], list(items[1]))

    def else_clause(self, items):
        return ("else", list(items[0]))

    def while_stmt(self, items):
        return While(condition=items[0], body=list(items[1]))

    def for_stmt(self, items):
        var = str(items[0])
        iterable = items[1]
        body = list(items[2])
        return For(var=var, iterable=iterable, body=body)

    def for_range_end(self, items):
        return Range(start=Literal(0), end=Literal(int(items[0])))

    def for_range_start_end(self, items):
        return Range(start=Literal(int(items[0])), end=Literal(int(items[1])))

    def for_each(self, items):
        return items[0]

    def return_stmt(self, items):
        return Return(value=items[0] if items else None)

    def print_stmt(self, items):
        return Print(value=items[0])

    def assign_stmt(self, items):
        target = str(items[0])
        op = str(items[1])
        value = items[2]
        return Assign(target=target, value=value, op=op)

    def expr_stmt(self, items):
        return items[0]

    @v_args(inline=True)
    def or_expr(self, *items):
        if len(items) == 1:
            return items[0]
        result = items[0]
        for item in items[1:]:
            result = BinOp(op="or", left=result, right=item)
        return result

    @v_args(inline=True)
    def and_expr(self, *items):
        if len(items) == 1:
            return items[0]
        result = items[0]
        for item in items[1:]:
            result = BinOp(op="and", left=result, right=item)
        return result

    def not_op(self, items):
        return UnaryOp(op="not", operand=items[0])

    @v_args(inline=True)
    def comparison(self, *items):
        if len(items) == 1:
            return items[0]
        # Handle chained comparisons by taking first pair
        left = items[0]
        op = str(items[1])
        right = items[2]
        return BinOp(op=op, left=left, right=right)

    @v_args(inline=True)
    def arith_expr(self, *items):
        if len(items) == 1:
            return items[0]
        result = items[0]
        i = 1
        while i < len(items):
            op = str(items[i])
            right = items[i + 1]
            result = BinOp(op=op, left=result, right=right)
            i += 2
        return result

    @v_args(inline=True)
    def term(self, *items):
        if len(items) == 1:
            return items[0]
        result = items[0]
        i = 1
        while i < len(items):
            op = str(items[i])
            right = items[i + 1]
            result = BinOp(op=op, left=result, right=right)
            i += 2
        return result

    def unary(self, items):
        op = str(items[0])
        return UnaryOp(op=op, operand=items[1])

    @v_args(inline=True)
    def power(self, *items):
        if len(items) == 1:
            return items[0]
        return BinOp(op="**", left=items[0], right=items[1])

    def input_expr(self, items):
        return Input(prompt=items[0])

    def length_expr(self, items):
        return Length(obj=items[0])

    def int_cast(self, items):
        return IntCast(value=items[0])

    def str_cast(self, items):
        return StrCast(value=items[0])

    def list_literal(self, items):
        return ListLiteral(elements=list(items))

    def call(self, items):
        name = str(items[0])
        args = items[1] if len(items) > 1 else []
        return Call(name=name, args=args)

    def args(self, items):
        return list(items)

    def index_expr(self, items):
        return Index(obj=items[0], index=items[1])

    def var(self, items):
        return Var(name=str(items[0]))

    def number(self, items):
        return Literal(value=int(items[0]))

    def float_num(self, items):
        return Literal(value=float(items[0]))

    def string(self, items):
        # Remove quotes
        return Literal(value=str(items[0])[1:-1])

    def true(self, items):
        return Literal(value=True)

    def false(self, items):
        return Literal(value=False)

    def none(self, items):
        return Literal(value=None)


_transformer = SlopTransformer()


def transform(tree):
    """Transform parse tree to AST."""
    return _transformer.transform(tree)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_transformer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add slopscript/transformer.py tests/test_transformer.py
git commit -m "feat: add AST transformer"
```

---

## Task 5: Python Emitter

**Files:**
- Create: `slopscript/emitter.py`
- Create: `tests/test_emitter.py`

**Step 1: Write emitter test**

```python
"""Test Python emitter."""
from slopscript.parser import parse
from slopscript.transformer import transform
from slopscript.emitter import emit


def test_emit_assignment():
    ast = transform(parse("x=5"))
    code = emit(ast)
    assert "x = 5" in code


def test_emit_function():
    ast = transform(parse("foo():\n  ^42"))
    code = emit(ast)
    assert "def foo():" in code
    assert "return 42" in code


def test_emit_if():
    ast = transform(parse("? x>5:\n  >x"))
    code = emit(ast)
    assert "if x > 5:" in code
    assert "print(x)" in code


def test_emit_while():
    ast = transform(parse("@ x<10:\n  x=x+1"))
    code = emit(ast)
    assert "while x < 10:" in code


def test_emit_for_range():
    ast = transform(parse("# i 10:\n  >i"))
    code = emit(ast)
    assert "for i in range(0, 10):" in code


def test_emit_booleans():
    ast = transform(parse("x=T"))
    code = emit(ast)
    assert "x = True" in code


def test_emit_logical():
    ast = transform(parse("? x>0 & y<10:\n  >x"))
    code = emit(ast)
    assert "if x > 0 and y < 10:" in code
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_emitter.py -v`
Expected: FAIL with ModuleNotFoundError

**Step 3: Implement emitter**

```python
"""Emit Python code from AST."""
from slopscript.ast_nodes import (
    Program, Function, If, While, For, Return,
    BinOp, UnaryOp, Call, Assign, Var, Literal,
    Print, Input, Length, IntCast, StrCast, ListLiteral, Index, Range
)


class PythonEmitter:
    def __init__(self):
        self.indent_level = 0
        self.indent_str = "    "

    def emit(self, node) -> str:
        method = f"emit_{type(node).__name__}"
        emitter = getattr(self, method, self.generic_emit)
        return emitter(node)

    def generic_emit(self, node):
        raise NotImplementedError(f"No emitter for {type(node).__name__}")

    def indent(self) -> str:
        return self.indent_str * self.indent_level

    def emit_Program(self, node: Program) -> str:
        lines = []
        for stmt in node.statements:
            lines.append(self.emit(stmt))
        return "\n".join(lines)

    def emit_Function(self, node: Function) -> str:
        params = ", ".join(node.params)
        lines = [f"{self.indent()}def {node.name}({params}):"]
        self.indent_level += 1
        for stmt in node.body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1
        return "\n".join(lines)

    def emit_If(self, node: If) -> str:
        lines = [f"{self.indent()}if {self.emit(node.condition)}:"]
        self.indent_level += 1
        for stmt in node.then_body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1

        for cond, body in node.elifs:
            lines.append(f"{self.indent()}elif {self.emit(cond)}:")
            self.indent_level += 1
            for stmt in body:
                lines.append(self.emit(stmt))
            self.indent_level -= 1

        if node.else_body:
            lines.append(f"{self.indent()}else:")
            self.indent_level += 1
            for stmt in node.else_body:
                lines.append(self.emit(stmt))
            self.indent_level -= 1

        return "\n".join(lines)

    def emit_While(self, node: While) -> str:
        lines = [f"{self.indent()}while {self.emit(node.condition)}:"]
        self.indent_level += 1
        for stmt in node.body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1
        return "\n".join(lines)

    def emit_For(self, node: For) -> str:
        iterable = self.emit(node.iterable)
        lines = [f"{self.indent()}for {node.var} in {iterable}:"]
        self.indent_level += 1
        for stmt in node.body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1
        return "\n".join(lines)

    def emit_Range(self, node: Range) -> str:
        start = self.emit(node.start)
        end = self.emit(node.end)
        return f"range({start}, {end})"

    def emit_Return(self, node: Return) -> str:
        if node.value:
            return f"{self.indent()}return {self.emit(node.value)}"
        return f"{self.indent()}return"

    def emit_Print(self, node: Print) -> str:
        return f"{self.indent()}print({self.emit(node.value)})"

    def emit_Assign(self, node: Assign) -> str:
        return f"{self.indent()}{node.target} {node.op} {self.emit(node.value)}"

    def emit_BinOp(self, node: BinOp) -> str:
        left = self.emit(node.left)
        right = self.emit(node.right)
        op = node.op
        # Map symbolic operators to Python keywords
        if op == "or":
            op = "or"
        elif op == "and":
            op = "and"
        return f"{left} {op} {right}"

    def emit_UnaryOp(self, node: UnaryOp) -> str:
        operand = self.emit(node.operand)
        if node.op == "not":
            return f"not {operand}"
        return f"{node.op}{operand}"

    def emit_Call(self, node: Call) -> str:
        args = ", ".join(self.emit(arg) for arg in node.args)
        return f"{node.name}({args})"

    def emit_Var(self, node: Var) -> str:
        return node.name

    def emit_Literal(self, node: Literal) -> str:
        if node.value is None:
            return "None"
        if isinstance(node.value, bool):
            return "True" if node.value else "False"
        if isinstance(node.value, str):
            return f'"{node.value}"'
        return str(node.value)

    def emit_ListLiteral(self, node: ListLiteral) -> str:
        elements = ", ".join(self.emit(e) for e in node.elements)
        return f"[{elements}]"

    def emit_Index(self, node: Index) -> str:
        return f"{self.emit(node.obj)}[{self.emit(node.index)}]"

    def emit_Input(self, node: Input) -> str:
        return f"input({self.emit(node.prompt)})"

    def emit_Length(self, node: Length) -> str:
        return f"len({self.emit(node.obj)})"

    def emit_IntCast(self, node: IntCast) -> str:
        return f"int({self.emit(node.value)})"

    def emit_StrCast(self, node: StrCast) -> str:
        return f"str({self.emit(node.value)})"


def emit(ast: Program) -> str:
    """Emit Python code from AST."""
    emitter = PythonEmitter()
    return emitter.emit(ast)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_emitter.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add slopscript/emitter.py tests/test_emitter.py
git commit -m "feat: add Python code emitter"
```

---

## Task 6: Token Counter

**Files:**
- Create: `slopscript/tokens.py`
- Create: `tests/test_tokens.py`

**Step 1: Write token counter test**

```python
"""Test token counter."""
from slopscript.tokens import count_tokens, compare_tokens


def test_count_tokens():
    count = count_tokens("def foo():\n    return 42")
    assert count > 0


def test_compare_tokens():
    slop = "foo():\n  ^42"
    python = "def foo():\n    return 42"
    result = compare_tokens(slop, python)
    assert "slop_tokens" in result
    assert "python_tokens" in result
    assert "savings_percent" in result
    assert result["slop_tokens"] < result["python_tokens"]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_tokens.py -v`
Expected: FAIL with ModuleNotFoundError

**Step 3: Implement token counter**

```python
"""Token counting utilities."""
import tiktoken


# Use cl100k_base (GPT-4 tokenizer) as reference
_encoder = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    """Count tokens in text using GPT-4 tokenizer."""
    return len(_encoder.encode(text))


def compare_tokens(slop_source: str, python_source: str) -> dict:
    """Compare token counts between SlopScript and Python."""
    slop_tokens = count_tokens(slop_source)
    python_tokens = count_tokens(python_source)
    savings = python_tokens - slop_tokens
    savings_percent = (savings / python_tokens * 100) if python_tokens > 0 else 0

    return {
        "slop_tokens": slop_tokens,
        "python_tokens": python_tokens,
        "savings": savings,
        "savings_percent": round(savings_percent, 1),
    }
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_tokens.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add slopscript/tokens.py tests/test_tokens.py
git commit -m "feat: add token counting utilities"
```

---

## Task 7: CLI Interface

**Files:**
- Create: `cli.py`

**Step 1: Write CLI**

```python
#!/usr/bin/env python3
"""SlopScript CLI - transpile .slop files to Python."""
import sys
from pathlib import Path
from slopscript.parser import parse
from slopscript.transformer import transform
from slopscript.emitter import emit
from slopscript.tokens import compare_tokens


def transpile(source: str) -> str:
    """Transpile SlopScript source to Python."""
    tree = parse(source)
    ast = transform(tree)
    return emit(ast)


def main():
    if len(sys.argv) < 2:
        print("Usage: python cli.py <file.slop> [--run] [--tokens]")
        sys.exit(1)

    filepath = Path(sys.argv[1])
    source = filepath.read_text()

    python_code = transpile(source)

    if "--tokens" in sys.argv:
        stats = compare_tokens(source, python_code)
        print(f"SlopScript: {stats['slop_tokens']} tokens")
        print(f"Python:     {stats['python_tokens']} tokens")
        print(f"Savings:    {stats['savings']} tokens ({stats['savings_percent']}%)")
        print("---")

    if "--run" in sys.argv:
        exec(python_code)
    else:
        print(python_code)


if __name__ == "__main__":
    main()
```

**Step 2: Create example file**

Create `examples/guess.slop`:

```
main():
  secret=42
  guess=0
  @ guess!=secret:
    guess=%<"Guess: "
    ? guess<secret:
      >"Too low"
    |? guess>secret:
      >"Too high"
  >"Correct!"

main()
```

**Step 3: Test CLI manually**

Run: `python cli.py examples/guess.slop --tokens`
Expected: Shows transpiled Python with token comparison

**Step 4: Commit**

```bash
git add cli.py examples/
git commit -m "feat: add CLI and example program"
```

---

## Task 8: Web Demo API

**Files:**
- Create: `web.py`
- Create: `static/index.html`

**Step 1: Create FastAPI server**

```python
"""Web demo for SlopScript."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from slopscript.parser import parse
from slopscript.transformer import transform
from slopscript.emitter import emit
from slopscript.tokens import compare_tokens


app = FastAPI(title="SlopScript Demo")


class TranspileRequest(BaseModel):
    source: str


class TranspileResponse(BaseModel):
    python: str
    slop_tokens: int
    python_tokens: int
    savings: int
    savings_percent: float
    error: str | None = None


@app.post("/api/transpile", response_model=TranspileResponse)
def transpile_endpoint(req: TranspileRequest):
    try:
        tree = parse(req.source)
        ast = transform(tree)
        python_code = emit(ast)
        stats = compare_tokens(req.source, python_code)
        return TranspileResponse(
            python=python_code,
            slop_tokens=stats["slop_tokens"],
            python_tokens=stats["python_tokens"],
            savings=stats["savings"],
            savings_percent=stats["savings_percent"],
        )
    except Exception as e:
        return TranspileResponse(
            python="",
            slop_tokens=0,
            python_tokens=0,
            savings=0,
            savings_percent=0,
            error=str(e),
        )


@app.get("/")
def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Step 2: Create frontend**

Create `static/index.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SlopScript - Token-Optimized Language</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: system-ui, -apple-system, sans-serif;
            background: #0f0f0f;
            color: #e0e0e0;
            min-height: 100vh;
            padding: 2rem;
        }
        h1 {
            text-align: center;
            margin-bottom: 0.5rem;
            color: #fff;
        }
        .subtitle {
            text-align: center;
            color: #888;
            margin-bottom: 2rem;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .editors {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
            margin-bottom: 1rem;
        }
        .editor-panel {
            background: #1a1a1a;
            border-radius: 8px;
            overflow: hidden;
        }
        .editor-header {
            background: #252525;
            padding: 0.75rem 1rem;
            font-weight: 600;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .token-badge {
            background: #333;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.85rem;
        }
        textarea {
            width: 100%;
            height: 400px;
            background: #1a1a1a;
            color: #e0e0e0;
            border: none;
            padding: 1rem;
            font-family: 'SF Mono', Monaco, monospace;
            font-size: 14px;
            resize: none;
            outline: none;
        }
        textarea:read-only {
            color: #a0e0a0;
        }
        .stats {
            display: flex;
            justify-content: center;
            gap: 2rem;
            padding: 1.5rem;
            background: #1a1a1a;
            border-radius: 8px;
        }
        .stat {
            text-align: center;
        }
        .stat-value {
            font-size: 2rem;
            font-weight: 700;
            color: #4ade80;
        }
        .stat-label {
            color: #888;
            font-size: 0.9rem;
        }
        .error {
            background: #3a1a1a;
            color: #ff6b6b;
            padding: 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>SlopScript</h1>
        <p class="subtitle">Token-optimized programming language for LLMs</p>

        <div id="error" class="error" style="display: none;"></div>

        <div class="editors">
            <div class="editor-panel">
                <div class="editor-header">
                    <span>SlopScript</span>
                    <span class="token-badge"><span id="slop-tokens">0</span> tokens</span>
                </div>
                <textarea id="slop-input" placeholder="Enter SlopScript code...">main():
  secret=42
  guess=0
  @ guess!=secret:
    guess=%<"Guess: "
    ? guess<secret:
      >"Too low"
    |? guess>secret:
      >"Too high"
  >"Correct!"

main()</textarea>
            </div>
            <div class="editor-panel">
                <div class="editor-header">
                    <span>Python Output</span>
                    <span class="token-badge"><span id="python-tokens">0</span> tokens</span>
                </div>
                <textarea id="python-output" readonly placeholder="Python output will appear here..."></textarea>
            </div>
        </div>

        <div class="stats">
            <div class="stat">
                <div class="stat-value" id="savings">0</div>
                <div class="stat-label">Tokens Saved</div>
            </div>
            <div class="stat">
                <div class="stat-value" id="percent">0%</div>
                <div class="stat-label">Reduction</div>
            </div>
        </div>
    </div>

    <script>
        const slopInput = document.getElementById('slop-input');
        const pythonOutput = document.getElementById('python-output');
        const slopTokens = document.getElementById('slop-tokens');
        const pythonTokens = document.getElementById('python-tokens');
        const savings = document.getElementById('savings');
        const percent = document.getElementById('percent');
        const errorDiv = document.getElementById('error');

        let debounceTimer;

        async function transpile() {
            const source = slopInput.value;

            try {
                const res = await fetch('/api/transpile', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ source })
                });

                const data = await res.json();

                if (data.error) {
                    errorDiv.textContent = data.error;
                    errorDiv.style.display = 'block';
                    pythonOutput.value = '';
                } else {
                    errorDiv.style.display = 'none';
                    pythonOutput.value = data.python;
                    slopTokens.textContent = data.slop_tokens;
                    pythonTokens.textContent = data.python_tokens;
                    savings.textContent = data.savings;
                    percent.textContent = data.savings_percent + '%';
                }
            } catch (e) {
                errorDiv.textContent = 'Connection error';
                errorDiv.style.display = 'block';
            }
        }

        slopInput.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(transpile, 300);
        });

        // Initial transpile
        transpile();
    </script>
</body>
</html>
```

**Step 3: Test web server**

Run: `python web.py`
Expected: Server starts on http://localhost:8000

**Step 4: Commit**

```bash
mkdir -p static
git add web.py static/
git commit -m "feat: add web demo with live transpilation"
```

---

## Task 9: Integration Test

**Files:**
- Create: `tests/test_integration.py`

**Step 1: Write integration test**

```python
"""Integration tests for full transpilation pipeline."""
from slopscript.parser import parse
from slopscript.transformer import transform
from slopscript.emitter import emit


def transpile(source: str) -> str:
    tree = parse(source)
    ast = transform(tree)
    return emit(ast)


def test_full_program():
    source = """
main():
  x=10
  @ x>0:
    >x
    x=x-1
  >"Done"

main()
"""
    python = transpile(source)
    assert "def main():" in python
    assert "while x > 0:" in python
    assert "print(x)" in python


def test_fibonacci():
    source = """
fib(n):
  ? n<=1:
    ^n
  ^fib(n-1)+fib(n-2)
"""
    python = transpile(source)
    assert "def fib(n):" in python
    assert "if n <= 1:" in python
    assert "return fib(n - 1) + fib(n - 2)" in python


def test_list_operations():
    source = """
nums=[1,2,3,4,5]
total=0
# n nums:
  total=total+n
>total
"""
    python = transpile(source)
    assert "nums = [1, 2, 3, 4, 5]" in python
    assert "for n in nums:" in python
```

**Step 2: Run integration tests**

Run: `pytest tests/test_integration.py -v`
Expected: PASS

**Step 3: Run all tests**

Run: `pytest -v`
Expected: All tests pass

**Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration tests"
```

---

## Summary

**Total tasks:** 9

**Estimated token savings:** 25-40% depending on program complexity

**To run the demo:**
1. `pip install -e ".[dev]"`
2. `python web.py`
3. Open http://localhost:8000
