# SlopScript Language Design

A token-optimized programming language designed for LLM code generation. Transpiles to Python.

## Motivation

Current programming languages optimize for human readability, but LLMs tokenize differently. SlopScript reduces token count by:
- Replacing keywords with single-character symbols
- Eliminating unnecessary syntax where context is unambiguous
- Using compact representations for common operations

## Syntax Reference

### Functions

```
; Definition (colon distinguishes from call)
main():
  ^42

; With parameters
add(x,y):
  ^x+y

; Call
add(1,2)
```

### Control Flow

| Construct | SlopScript | Python |
|-----------|------------|--------|
| If | `? cond:` | `if cond:` |
| Elif | `\|? cond:` | `elif cond:` |
| Else | `\|:` | `else:` |
| While | `@ cond:` | `while cond:` |
| For range | `# i 10:` | `for i in range(10):` |
| For range | `# i 5..10:` | `for i in range(5,10):` |
| For each | `# item list:` | `for item in list:` |
| Return | `^expr` | `return expr` |

### Data Types

| Type | SlopScript | Python |
|------|------------|--------|
| Integer | `42` | `42` |
| Float | `3.14` | `3.14` |
| String | `"hello"` | `"hello"` |
| Boolean | `T` / `F` | `True` / `False` |
| None | `N` | `None` |
| List | `[1,2,3]` | `[1,2,3]` |

### Operators

| Category | Operators |
|----------|-----------|
| Arithmetic | `+` `-` `*` `/` `%` `**` |
| Comparison | `==` `!=` `<` `>` `<=` `>=` |
| Logical | `&` (and) `\|` (or) `!` (not) |
| Assignment | `=` `+=` `-=` |

### Built-in Functions

| SlopScript | Python | Description |
|------------|--------|-------------|
| `>expr` | `print(expr)` | Print |
| `<"prompt"` | `input("prompt")` | Input |
| `#list` | `len(list)` | Length |
| `%"42"` | `int("42")` | Int cast |
| `$42` | `str(42)` | String cast |

### Comments

```
; This is a comment
```

## Example Program

Number guessing game in SlopScript:

```
main():
  secret = 42
  guess = 0
  @ guess != secret:
    guess = %<"Guess: "
    ? guess < secret:
      >"Too low"
    |? guess > secret:
      >"Too high"
  >"Correct!"

main()
```

Equivalent Python:

```python
def main():
    secret = 42
    guess = 0
    while guess != secret:
        guess = int(input("Guess: "))
        if guess < secret:
            print("Too low")
        elif guess > secret:
            print("Too high")
    print("Correct!")

main()
```

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Parser    │ ──▶ │     AST     │ ──▶ │  Emitter    │
│  (Lark)     │     │   (nodes)   │     │  (Python)   │
└─────────────┘     └─────────────┘     └─────────────┘
```

### Components

1. **grammar.lark** - Lark grammar definition
2. **parser.py** - Parse source → Lark tree
3. **ast_nodes.py** - Dataclass AST nodes
4. **transformer.py** - Lark tree → AST nodes
5. **emitter.py** - AST → Python code
6. **tokens.py** - Token counting (tiktoken)
7. **cli.py** - Command-line interface
8. **web.py** - Demo API endpoint

## File Structure

```
slopscript/
├── slopscript/
│   ├── __init__.py
│   ├── grammar.lark
│   ├── parser.py
│   ├── ast_nodes.py
│   ├── transformer.py
│   ├── emitter.py
│   └── tokens.py
├── cli.py
├── web.py
├── examples/
│   └── guess.slop
├── tests/
│   └── test_transpile.py
└── pyproject.toml
```

## Demo

Web UI showing:
1. SlopScript input editor
2. Transpiled Python output
3. Token count comparison (SlopScript vs Python)
4. Percentage savings
