"""Transpile SSv2 to Python for demo purposes."""

import re
import tiktoken

enc = tiktoken.get_encoding("cl100k_base")


# Pre-defined Python equivalents for common SSv2 patterns
PATTERNS = {
    # Fibonacci
    r"F\{_2<\?\{\}\{_1-F\\2-F\+\}\}": """def F(n):
    if n < 2:
        return n
    return F(n-1) + F(n-2)""",

    # Factorial (recursive)
    r"G\{_2<\?\{\.1\}\{_1-G\*\}\}": """def G(n):
    if n < 2:
        return 1
    return n * G(n-1)""",

    # Is Even
    r"E\{2%0=\}": """def E(n):
    return n % 2 == 0""",

    # Max with variables
    r"M\{b:a:a b>\?\{a\}\{b\}\}": """def M(a, b):
    if a > b:
        return a
    return b""",

    # GCD with while loop
    r"G\{b:a:b 0=!@\{a b%c:b a:c b:b 0=!\}a\}": """def G(a, b):
    while b != 0:
        a, b = b, a % b
    return a""",
}


def to_python_demo(ssv2_code: str) -> str:
    """Generate demo Python showing the algorithm."""
    result_lines = []
    remaining = ssv2_code

    # Match known patterns
    for pattern, python in PATTERNS.items():
        if re.search(pattern, remaining):
            result_lines.append(python)
            remaining = re.sub(pattern, '', remaining)

    # Handle simple expressions
    # "5 3+;" -> print(5 + 3)
    simple_expr = re.match(r'^(\d+)\s+(\d+)([+\-*/]);?$', remaining.strip())
    if simple_expr:
        a, b, op = simple_expr.groups()
        result_lines.append(f"print({a} {op} {b})")
        remaining = ""

    # Handle function calls with numbers: "10F" or "6G" etc
    call_pattern = r'(\d+)([A-Z]);?'
    calls = re.findall(call_pattern, remaining)
    for num, func in calls:
        result_lines.append(f"print({func}({num}))")

    # Handle two-arg calls: "8 5M" or "24 36G"
    two_arg_pattern = r'(\d+)\s+(\d+)([A-Z]);?'
    two_arg_calls = re.findall(two_arg_pattern, remaining)
    for a, b, func in two_arg_calls:
        result_lines.append(f"print({func}({a}, {b}))")

    if result_lines:
        return '\n\n'.join(result_lines)

    # Fallback - show a comment with the SSv2 code
    return f"# SSv2: {ssv2_code}\n# (Complex expression - see SSv2 reference)"


def compare_tokens(ssv2_code: str, python_code: str) -> dict:
    """Compare token counts between SSv2 and Python."""
    ssv2_tokens = len(enc.encode(ssv2_code))
    python_tokens = len(enc.encode(python_code))
    savings = python_tokens - ssv2_tokens
    savings_pct = (savings / python_tokens * 100) if python_tokens > 0 else 0

    return {
        "ssv2_tokens": ssv2_tokens,
        "python_tokens": python_tokens,
        "savings": savings,
        "savings_percent": round(savings_pct, 1),
    }
