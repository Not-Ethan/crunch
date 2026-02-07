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
