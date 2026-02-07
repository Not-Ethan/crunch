"""
SlopScript v2 - Stack-based token-optimized language.

Design principles:
- Stack-based (RPN) - saves ~70% tokens on expressions
- Single-letter names - a-z vars, A-Z functions
- No spaces needed - everything concatenated
- Braces for blocks - no indentation tokens
- Postfix operators - 53+ instead of 5+3

Syntax:
  42      - push number to stack
  a-z     - push variable value to stack
  a:      - store top of stack in variable a
  A-Z     - call function (pops args from stack, pushes result)
  A{...}  - define function A with body in braces
  + - * / % - arithmetic (pop 2, push result)
  < > =   - comparison (pop 2, push 1 or 0)
  !       - logical not
  &       - logical and
  |       - logical or
  ?{...}  - if top is truthy, execute block
  ?{...}{...} - if-else
  @{...}  - while top is truthy, execute block (re-checks each iter)
  _       - dup (duplicate top)
  .       - drop (discard top)
  \\      - swap top two
  ^       - return (exit function with top of stack)
  ;       - print top of stack
  "..."   - push string
  [...]   - push list
  #       - length
  ,       - get index (pop index, pop list, push element)

Example - Fibonacci:
  Python:  def fib(n): return n if n <= 1 else fib(n-1) + fib(n-2)
  SSv2:    F{_2<?{}{_1-F\\2-F+}}

Example - Factorial:
  Python:  def fact(n): r=1; while n>1: r*=n; n-=1; return r
  SSv2:    G{1r:_1>@{_r*r:1-}r}

Example - Guessing game:
  Python:  secret=42; guess=0; while guess!=secret: guess=int(input()); ...
  SSv2:    42s:0g:g s=!@{"Guess:">~g:g s<?{"Low";}{g s>?{"High";}{}}g s=!}
"""

from typing import Any
from dataclasses import dataclass
import re


@dataclass
class Function:
    body: str


class SSv2:
    """SlopScript v2 virtual machine."""

    def __init__(self):
        self.stack: list[Any] = []
        self.vars: dict[str, Any] = {}
        self.funcs: dict[str, Function] = {}
        self.output: list[str] = []

    def push(self, val: Any):
        self.stack.append(val)

    def pop(self) -> Any:
        if not self.stack:
            raise RuntimeError("Stack underflow")
        return self.stack.pop()

    def peek(self) -> Any:
        if not self.stack:
            raise RuntimeError("Stack empty")
        return self.stack[-1]

    def run(self, code: str) -> Any:
        """Execute SSv2 code and return top of stack."""
        self.execute(code)
        return self.stack[-1] if self.stack else None

    def execute(self, code: str, return_on_caret: bool = False):
        """Execute code string."""
        i = 0
        while i < len(code):
            c = code[i]

            # Numbers - collect all digits
            if c.isdigit():
                j = i
                while j < len(code) and code[j].isdigit():
                    j += 1
                self.push(int(code[i:j]))
                i = j
                continue

            # String literal
            if c == '"':
                j = i + 1
                while j < len(code) and code[j] != '"':
                    j += 1
                self.push(code[i+1:j])
                i = j + 1
                continue

            # List literal
            if c == '[':
                # Find matching ]
                depth = 1
                j = i + 1
                while j < len(code) and depth > 0:
                    if code[j] == '[': depth += 1
                    elif code[j] == ']': depth -= 1
                    j += 1
                # Parse list contents (comma-separated)
                inner = code[i+1:j-1]
                if inner:
                    # Execute inner to build list
                    old_stack = self.stack
                    self.stack = []
                    self.execute(inner)
                    lst = self.stack
                    self.stack = old_stack
                    self.push(lst)
                else:
                    self.push([])
                i = j
                continue

            # Variable reference (lowercase)
            if c.islower() and (i + 1 >= len(code) or code[i + 1] != ':'):
                self.push(self.vars.get(c, 0))
                i += 1
                continue

            # Variable assignment (lowercase followed by :)
            if c.islower() and i + 1 < len(code) and code[i + 1] == ':':
                self.vars[c] = self.pop()
                i += 2
                continue

            # Function definition (uppercase followed by {)
            if c.isupper() and i + 1 < len(code) and code[i + 1] == '{':
                # Find matching }
                depth = 1
                j = i + 2
                while j < len(code) and depth > 0:
                    if code[j] == '{': depth += 1
                    elif code[j] == '}': depth -= 1
                    j += 1
                body = code[i+2:j-1]
                self.funcs[c] = Function(body=body)
                i = j
                continue

            # Function call (uppercase, not followed by {)
            if c.isupper() and (i + 1 >= len(code) or code[i + 1] != '{'):
                if c not in self.funcs:
                    raise RuntimeError(f"Undefined function: {c}")
                func = self.funcs[c]
                try:
                    self.execute(func.body, return_on_caret=True)
                except ReturnException:
                    pass
                i += 1
                continue

            # Operators
            if c == '+':
                b, a = self.pop(), self.pop()
                self.push(a + b)
            elif c == '-':
                b, a = self.pop(), self.pop()
                self.push(a - b)
            elif c == '*':
                b, a = self.pop(), self.pop()
                self.push(a * b)
            elif c == '/':
                b, a = self.pop(), self.pop()
                self.push(a // b)  # Integer division
            elif c == '%':
                b, a = self.pop(), self.pop()
                self.push(a % b)
            elif c == '<':
                b, a = self.pop(), self.pop()
                self.push(1 if a < b else 0)
            elif c == '>':
                b, a = self.pop(), self.pop()
                self.push(1 if a > b else 0)
            elif c == '=':
                b, a = self.pop(), self.pop()
                self.push(1 if a == b else 0)
            elif c == '!':
                a = self.pop()
                self.push(0 if a else 1)
            elif c == '&':
                b, a = self.pop(), self.pop()
                self.push(1 if a and b else 0)
            elif c == '|':
                b, a = self.pop(), self.pop()
                self.push(1 if a or b else 0)

            # Stack operations
            elif c == '_':  # dup
                self.push(self.peek())
            elif c == '.':  # drop
                self.pop()
            elif c == '\\':  # swap
                b, a = self.pop(), self.pop()
                self.push(b)
                self.push(a)

            # Control flow
            elif c == '?':
                # Conditional: ?{then} or ?{then}{else}
                cond = self.pop()
                # Find then block
                if i + 1 >= len(code) or code[i + 1] != '{':
                    raise RuntimeError("Expected { after ?")
                depth = 1
                j = i + 2
                while j < len(code) and depth > 0:
                    if code[j] == '{': depth += 1
                    elif code[j] == '}': depth -= 1
                    j += 1
                then_block = code[i+2:j-1]
                i = j

                # Check for else block
                else_block = None
                if i < len(code) and code[i] == '{':
                    depth = 1
                    j = i + 1
                    while j < len(code) and depth > 0:
                        if code[j] == '{': depth += 1
                        elif code[j] == '}': depth -= 1
                        j += 1
                    else_block = code[i+1:j-1]
                    i = j

                if cond:
                    self.execute(then_block, return_on_caret)
                elif else_block is not None:
                    self.execute(else_block, return_on_caret)
                continue

            elif c == '@':
                # While loop: @{body}
                # Semantics: peek top, if truthy -> pop, execute body, repeat
                #            if falsy -> pop, exit loop
                if i + 1 >= len(code) or code[i + 1] != '{':
                    raise RuntimeError("Expected { after @")
                depth = 1
                j = i + 2
                while j < len(code) and depth > 0:
                    if code[j] == '{': depth += 1
                    elif code[j] == '}': depth -= 1
                    j += 1
                body = code[i+2:j-1]
                i = j

                # Execute while top of stack is truthy
                while self.stack and self.peek():
                    self.pop()  # consume the condition
                    try:
                        self.execute(body, return_on_caret)
                    except ReturnException:
                        raise
                # Pop the falsy value when we exit
                if self.stack:
                    self.pop()
                continue

            elif c == '^':
                # Return
                if return_on_caret:
                    raise ReturnException()
                return

            elif c == ';':
                # Print
                val = self.pop()
                self.output.append(str(val))

            elif c == '#':
                # Length
                val = self.pop()
                self.push(len(val))

            elif c == ',':
                # Index: pop index, pop list, push element
                idx = self.pop()
                lst = self.pop()
                self.push(lst[idx])

            elif c == 'R':
                # Repeat N times: R{body} - pops N, executes body N times
                # 'i' variable is set to iteration (0 to N-1)
                n = self.pop()
                if i + 1 >= len(code) or code[i + 1] != '{':
                    raise RuntimeError("Expected { after R")
                depth = 1
                j = i + 2
                while j < len(code) and depth > 0:
                    if code[j] == '{': depth += 1
                    elif code[j] == '}': depth -= 1
                    j += 1
                body = code[i+2:j-1]
                i = j

                for iteration in range(int(n)):
                    self.vars['i'] = iteration
                    try:
                        self.execute(body, return_on_caret)
                    except ReturnException:
                        raise
                continue

            elif c == '~':
                # Input (as int)
                val = input()
                self.push(int(val))

            elif c == '`':
                # Input (as string)
                val = input()
                self.push(val)

            elif c in ' \n\t':
                # Whitespace allowed but ignored
                pass

            else:
                raise RuntimeError(f"Unknown character: {c}")

            i += 1


class ReturnException(Exception):
    """Used to implement return (^) from functions."""
    pass


def transpile_to_python(code: str) -> str:
    """
    Transpile SSv2 code to Python.
    This is a simplified transpiler for demonstration.
    """
    # For now, just run it and show equivalent Python
    # A full transpiler would do proper AST conversion
    lines = []
    lines.append("# Transpiled from SSv2")
    lines.append("_stack = []")
    lines.append("_vars = {}")
    lines.append("")

    # TODO: implement proper transpilation
    # For now, we just show the execution model
    lines.append(f"# Original SSv2: {repr(code)}")
    lines.append("# (Full transpilation not yet implemented)")

    return "\n".join(lines)


# Convenience function
def run(code: str) -> Any:
    """Run SSv2 code and return result."""
    vm = SSv2()
    return vm.run(code)


def execute(code: str) -> tuple[Any, list[str]]:
    """Run SSv2 code and return (result, outputs)."""
    vm = SSv2()
    result = vm.run(code)
    return result, vm.output
