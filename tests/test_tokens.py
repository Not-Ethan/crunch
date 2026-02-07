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
