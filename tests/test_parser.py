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
