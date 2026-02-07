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
