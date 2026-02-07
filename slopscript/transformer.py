"""Transform Lark parse tree to AST nodes."""
from lark import Transformer as LarkTransformer, Token
from slopscript.ast_nodes import (
    Program, Function, If, While, For, Return,
    BinOp, UnaryOp, Call, Assign, Var, Literal,
    Print, Input, Length, IntCast, StrCast, ListLiteral, Index, Range
)


class SlopTransformer(LarkTransformer):
    """Transform Lark parse tree to SlopScript AST."""

    # Program entry point
    def start(self, items):
        return Program(statements=list(items))

    # Function definition
    def function_def(self, items):
        # Filter out tokens (LPAR, RPAR, etc.)
        filtered = [item for item in items if not isinstance(item, Token)]

        # First item is always the name (Token)
        name = str(items[0])

        # Find params and block
        params = []
        body = []
        for item in filtered:
            if isinstance(item, list) and all(isinstance(p, str) for p in item):
                params = item
            elif isinstance(item, list):
                body = item

        return Function(name=name, params=params, body=body)

    def params(self, items):
        return [str(item) for item in items]

    def block(self, items):
        return list(items)

    # Control flow
    def if_stmt(self, items):
        # First item is condition, second is then_body (from block)
        condition = items[0]
        then_body = items[1]

        elifs = []
        else_body = None

        for item in items[2:]:
            if isinstance(item, tuple) and item[0] == 'elif':
                elifs.append((item[1], item[2]))
            elif isinstance(item, tuple) and item[0] == 'else':
                else_body = item[1]

        return If(condition=condition, then_body=then_body, elifs=elifs, else_body=else_body)

    def elif_clause(self, items):
        return ('elif', items[0], items[1])

    def else_clause(self, items):
        return ('else', items[0])

    def while_stmt(self, items):
        condition = items[0]
        body = items[1]
        return While(condition=condition, body=body)

    def for_stmt(self, items):
        var = str(items[0])
        iterable = items[1]
        body = items[2]
        return For(var=var, iterable=iterable, body=body)

    def for_iter(self, items):
        return items[0]

    def for_range_end(self, items):
        end = int(items[0])
        return Range(start=Literal(0), end=Literal(end))

    def for_range_start_end(self, items):
        start = int(items[0])
        end = int(items[1])
        return Range(start=Literal(start), end=Literal(end))

    # Statements
    def return_stmt(self, items):
        value = items[0] if items else Literal(None)
        return Return(value=value)

    def print_stmt(self, items):
        # First item is the GT token, second is the expression
        value = items[1] if len(items) > 1 else items[0]
        # Filter out Token objects
        for item in items:
            if not isinstance(item, Token):
                return Print(value=item)
        return Print(value=Literal(None))

    def assign_stmt(self, items):
        target = str(items[0])
        op = str(items[1])
        value = items[2]
        return Assign(target=target, value=value, op=op)

    def expr_stmt(self, items):
        return items[0]

    # Expressions - Binary operators
    def or_expr(self, items):
        # Handle chained or expressions: a | b | c
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token) and str(items[i]) == '|':
                result = BinOp(op='|', left=result, right=items[i + 1])
                i += 2
            else:
                i += 1
        return result

    def and_expr(self, items):
        # Handle chained and expressions: a & b & c
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token) and str(items[i]) == '&':
                result = BinOp(op='&', left=result, right=items[i + 1])
                i += 2
            else:
                i += 1
        return result

    def not_op(self, items):
        return UnaryOp(op='!', operand=items[0])

    def comparison(self, items):
        # Handle comparison chains: a < b < c
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], str):  # comparison_op result
                op = items[i]
                result = BinOp(op=op, left=result, right=items[i + 1])
                i += 2
            else:
                i += 1
        return result

    def comparison_op(self, items):
        return str(items[0])

    def arith_expr(self, items):
        # Handle addition/subtraction chains
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token):
                op = str(items[i])
                result = BinOp(op=op, left=result, right=items[i + 1])
                i += 2
            else:
                i += 1
        return result

    def term(self, items):
        # Handle multiplication/division/modulo chains
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token):
                op = str(items[i])
                result = BinOp(op=op, left=result, right=items[i + 1])
                i += 2
            else:
                i += 1
        return result

    def unary(self, items):
        op = str(items[0])
        operand = items[1]
        return UnaryOp(op=op, operand=operand)

    def power(self, items):
        if len(items) == 1:
            return items[0]
        # items: [base, '**', exponent]
        base = items[0]
        exponent = items[2] if len(items) > 2 else items[1]
        return BinOp(op='**', left=base, right=exponent)

    # Postfix expressions
    def index_access(self, items):
        # items: [obj, '[', index, ']']
        obj = items[0]
        # Find the index expression (not a Token)
        for item in items[1:]:
            if not isinstance(item, Token):
                return Index(obj=obj, index=item)
        return Index(obj=obj, index=items[1])

    # Atoms
    def group(self, items):
        # Just return the inner expression
        for item in items:
            if not isinstance(item, Token):
                return item
        return items[0]

    def call(self, items):
        name = str(items[0])
        # Find args list
        args = []
        for item in items:
            if isinstance(item, list):
                args = item
                break
        return Call(name=name, args=args)

    def args(self, items):
        return list(items)

    def var(self, items):
        return Var(name=str(items[0]))

    def number(self, items):
        return Literal(value=int(items[0]))

    def float_num(self, items):
        return Literal(value=float(items[0]))

    def string(self, items):
        # Remove surrounding quotes
        s = str(items[0])
        return Literal(value=s[1:-1])

    def true(self, items):
        return Literal(value=True)

    def false(self, items):
        return Literal(value=False)

    def none(self, items):
        return Literal(value=None)

    # Built-ins
    def input_expr(self, items):
        # items: ['<', prompt_expr]
        for item in items:
            if not isinstance(item, Token):
                return Input(prompt=item)
        return Input(prompt=Literal(""))

    def length_expr(self, items):
        # items: ['#', obj_expr]
        for item in items:
            if not isinstance(item, Token):
                return Length(obj=item)
        return Length(obj=items[0])

    def int_cast(self, items):
        # items: ['%', value_expr]
        for item in items:
            if not isinstance(item, Token):
                return IntCast(value=item)
        return IntCast(value=items[0])

    def str_cast(self, items):
        # items: ['$', value_expr]
        for item in items:
            if not isinstance(item, Token):
                return StrCast(value=item)
        return StrCast(value=items[0])

    def list_literal(self, items):
        # Filter out '[' and ']' tokens
        elements = [item for item in items if not isinstance(item, Token)]
        return ListLiteral(elements=elements)


_transformer = SlopTransformer()


def transform(tree):
    """Transform parse tree to AST."""
    return _transformer.transform(tree)
