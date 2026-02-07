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
