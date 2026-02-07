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
