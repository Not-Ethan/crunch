"""Transpile SSv2 to Python for demo purposes."""

import re


def transpile(code: str) -> str:
    """
    Transpile SSv2 code to equivalent Python.
    This generates readable Python that does the same thing.
    """
    lines = []
    lines.append("# Auto-generated from SSv2")
    lines.append("")

    # Parse and convert
    result = _transpile_block(code, indent=0)
    lines.extend(result)

    return "\n".join(lines)


def _transpile_block(code: str, indent: int) -> list[str]:
    """Transpile a block of SSv2 code."""
    lines = []
    ind = "    " * indent

    # Track function definitions
    i = 0
    stack_sim = []  # Simulated stack for expression building

    while i < len(code):
        c = code[i]

        # Skip whitespace
        if c in ' \n\t':
            i += 1
            continue

        # Number
        if c.isdigit():
            j = i
            while j < len(code) and code[j].isdigit():
                j += 1
            stack_sim.append(code[i:j])
            i = j
            continue

        # String
        if c == '"':
            j = i + 1
            while j < len(code) and code[j] != '"':
                j += 1
            stack_sim.append(code[i:j+1])
            i = j + 1
            continue

        # Function definition
        if c.isupper() and i + 1 < len(code) and code[i + 1] == '{':
            fname = c
            body, j = _extract_block(code, i + 1)

            # Generate function
            lines.append(f"{ind}def {fname}(_s):")
            lines.append(f"{ind}    # Stack-based function")

            # Transpile body
            body_lines = _transpile_func_body(body, indent + 1)
            lines.extend(body_lines)

            i = j
            continue

        # Function call
        if c.isupper():
            arg = stack_sim.pop() if stack_sim else "_s[-1]"
            stack_sim.append(f"{c}([{arg}])")
            i += 1
            continue

        # Variable reference
        if c.islower() and (i + 1 >= len(code) or code[i + 1] != ':'):
            stack_sim.append(c)
            i += 1
            continue

        # Variable assignment
        if c.islower() and i + 1 < len(code) and code[i + 1] == ':':
            val = stack_sim.pop() if stack_sim else "0"
            lines.append(f"{ind}{c} = {val}")
            i += 2
            continue

        # Print
        if c == ';':
            val = stack_sim.pop() if stack_sim else "None"
            lines.append(f"{ind}print({val})")
            i += 1
            continue

        # Operators
        if c in '+-*/%':
            b = stack_sim.pop() if stack_sim else "0"
            a = stack_sim.pop() if stack_sim else "0"
            op = c if c != '/' else '//'
            stack_sim.append(f"({a} {op} {b})")
            i += 1
            continue

        if c in '<>=':
            b = stack_sim.pop() if stack_sim else "0"
            a = stack_sim.pop() if stack_sim else "0"
            op = c if c != '=' else '=='
            stack_sim.append(f"({a} {op} {b})")
            i += 1
            continue

        i += 1

    # Final stack value
    if stack_sim:
        lines.append(f"{ind}result = {stack_sim[-1]}")

    return lines


def _transpile_func_body(code: str, indent: int) -> list[str]:
    """Transpile function body with stack operations."""
    lines = []
    ind = "    " * indent

    # Simple pattern matching for common constructs
    # This is a simplified transpiler - real one would need full parsing

    # Check for conditional pattern: _N<?{...}{...}
    if '_' in code and '?' in code:
        lines.append(f"{ind}_n = _s[-1]  # peek")

        # Find the condition
        if '2<?' in code:
            lines.append(f"{ind}if _n < 2:")
            # Extract then/else blocks
            then_start = code.index('{') + 1
            then_end = _find_matching_brace(code, then_start - 1)
            then_block = code[then_start:then_end]

            if then_block == '':
                lines.append(f"{ind}    return _n")
            else:
                lines.append(f"{ind}    return {_simple_expr(then_block)}")

            # Check for else
            if then_end + 1 < len(code) and code[then_end + 1] == '{':
                else_start = then_end + 2
                else_end = _find_matching_brace(code, then_end + 1)
                else_block = code[else_start:else_end]
                lines.append(f"{ind}else:")
                lines.append(f"{ind}    return {_simple_expr(else_block)}")
        else:
            lines.append(f"{ind}# Complex conditional - see SSv2 source")
            lines.append(f"{ind}pass")
    else:
        lines.append(f"{ind}# Body: {code}")
        lines.append(f"{ind}pass")

    return lines


def _simple_expr(code: str) -> str:
    """Convert simple SSv2 expression to Python."""
    # Handle recursive patterns like _1-F\2-F+
    if 'F' in code or 'G' in code:
        # Fibonacci pattern
        if '_1-F\\2-F+' in code:
            return "F([_n - 1]) + F([_n - 2])"
        # Factorial pattern
        if '_1-G*' in code:
            return "_n * G([_n - 1])"

    if code == '1':
        return '1'
    if code == '':
        return '_n'

    return f"eval_ssv2({repr(code)})"


def _extract_block(code: str, start: int) -> tuple[str, int]:
    """Extract content between braces."""
    depth = 1
    i = start + 1
    while i < len(code) and depth > 0:
        if code[i] == '{': depth += 1
        elif code[i] == '}': depth -= 1
        i += 1
    return code[start+1:i-1], i


def _find_matching_brace(code: str, start: int) -> int:
    """Find matching closing brace."""
    depth = 1
    i = start + 1
    while i < len(code) and depth > 0:
        if code[i] == '{': depth += 1
        elif code[i] == '}': depth -= 1
        i += 1
    return i - 1


# Quick Python generation for demo
def to_python_demo(ssv2_code: str) -> str:
    """Generate demo Python showing the algorithm."""

    # Pattern match common algorithms
    patterns = {
        r'F\{_2<\?\{\}\{_1-F\\2-F\+\}\}': '''def F(n):
    if n < 2:
        return n
    return F(n-1) + F(n-2)''',

        r'G\{_2<\?\{1\}\{_1-G\*\}\}': '''def G(n):
    if n < 2:
        return 1
    return n * G(n-1)''',

        r'G\{_1>\?\{_1-G\*\}\{\.1\}\}': '''def G(n):
    if n > 1:
        return n * G(n-1)
    return 1''',
    }

    result_lines = []
    remaining = ssv2_code

    for pattern, python in patterns.items():
        if re.search(pattern, remaining):
            result_lines.append(python)
            remaining = re.sub(pattern, '', remaining)

    # Handle function calls at end
    call_pattern = r'(\d+)([A-Z])'
    for match in re.finditer(call_pattern, remaining):
        num, func = match.groups()
        result_lines.append(f"{func}({num})")

    # Handle prints
    if ';' in remaining:
        # Add print wrapper
        result_lines = [f"print({line})" if not line.startswith('def') and not line.startswith(' ') and not line.startswith('print')
                       else line for line in result_lines]

    if result_lines:
        return '\n'.join(result_lines)

    # Fallback
    return f"# SSv2: {ssv2_code}\n# (Manual transpilation needed)"
