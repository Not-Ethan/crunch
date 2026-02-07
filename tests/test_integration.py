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
# i 5:
  total=total+nums[i]
>total
"""
    python = transpile(source)
    assert "nums = [1, 2, 3, 4, 5]" in python
    assert "for i in range(0, 5):" in python
    assert "total = total + nums[i]" in python
