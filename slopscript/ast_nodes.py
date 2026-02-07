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
