"""Emit Python code from AST."""
from slopscript.ast_nodes import (
    Program, Function, If, While, For, Return,
    BinOp, UnaryOp, Call, Assign, Var, Literal,
    Print, Input, Length, IntCast, StrCast, ListLiteral, Index, Range
)


class PythonEmitter:
    """Emit Python code from SlopScript AST."""

    def __init__(self):
        self.indent_level = 0
        self.indent_str = "    "

    def emit(self, node) -> str:
        """Emit code for a node by dispatching to the appropriate method."""
        method = f"emit_{type(node).__name__}"
        emitter = getattr(self, method, self.generic_emit)
        return emitter(node)

    def generic_emit(self, node):
        """Fallback for unhandled node types."""
        raise NotImplementedError(f"No emitter for {type(node).__name__}")

    def indent(self) -> str:
        """Return current indentation string."""
        return self.indent_str * self.indent_level

    def emit_Program(self, node: Program) -> str:
        """Emit program statements."""
        lines = []
        for stmt in node.statements:
            lines.append(self.emit(stmt))
        return "\n".join(lines)

    def emit_Function(self, node: Function) -> str:
        """Emit function definition."""
        params = ", ".join(node.params)
        lines = [f"{self.indent()}def {node.name}({params}):"]
        self.indent_level += 1
        if node.body:
            for stmt in node.body:
                lines.append(self.emit(stmt))
        else:
            lines.append(f"{self.indent()}pass")
        self.indent_level -= 1
        return "\n".join(lines)

    def emit_If(self, node: If) -> str:
        """Emit if statement with elif and else clauses."""
        cond = self.emit(node.condition)
        lines = [f"{self.indent()}if {cond}:"]
        self.indent_level += 1
        for stmt in node.then_body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1

        # Handle elif clauses
        for elif_cond, elif_body in node.elifs:
            cond = self.emit(elif_cond)
            lines.append(f"{self.indent()}elif {cond}:")
            self.indent_level += 1
            for stmt in elif_body:
                lines.append(self.emit(stmt))
            self.indent_level -= 1

        # Handle else clause
        if node.else_body:
            lines.append(f"{self.indent()}else:")
            self.indent_level += 1
            for stmt in node.else_body:
                lines.append(self.emit(stmt))
            self.indent_level -= 1

        return "\n".join(lines)

    def emit_While(self, node: While) -> str:
        """Emit while loop."""
        cond = self.emit(node.condition)
        lines = [f"{self.indent()}while {cond}:"]
        self.indent_level += 1
        for stmt in node.body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1
        return "\n".join(lines)

    def emit_For(self, node: For) -> str:
        """Emit for loop."""
        iterable = self.emit(node.iterable)
        lines = [f"{self.indent()}for {node.var} in {iterable}:"]
        self.indent_level += 1
        for stmt in node.body:
            lines.append(self.emit(stmt))
        self.indent_level -= 1
        return "\n".join(lines)

    def emit_Return(self, node: Return) -> str:
        """Emit return statement."""
        value = self.emit(node.value)
        return f"{self.indent()}return {value}"

    def emit_Print(self, node: Print) -> str:
        """Emit print statement."""
        value = self.emit(node.value)
        return f"{self.indent()}print({value})"

    def emit_Assign(self, node: Assign) -> str:
        """Emit assignment statement."""
        value = self.emit(node.value)
        return f"{self.indent()}{node.target} {node.op} {value}"

    def emit_BinOp(self, node: BinOp) -> str:
        """Emit binary operation."""
        left = self.emit(node.left)
        right = self.emit(node.right)
        # Map SlopScript operators to Python
        op_map = {
            '&': 'and',
            '|': 'or',
        }
        op = op_map.get(node.op, node.op)
        return f"{left} {op} {right}"

    def emit_UnaryOp(self, node: UnaryOp) -> str:
        """Emit unary operation."""
        operand = self.emit(node.operand)
        op_map = {
            '!': 'not ',
        }
        op = op_map.get(node.op, node.op)
        return f"{op}{operand}"

    def emit_Call(self, node: Call) -> str:
        """Emit function call."""
        args = ", ".join(self.emit(arg) for arg in node.args)
        return f"{node.name}({args})"

    def emit_Var(self, node: Var) -> str:
        """Emit variable reference."""
        return node.name

    def emit_Literal(self, node: Literal) -> str:
        """Emit literal value."""
        if node.value is True:
            return "True"
        elif node.value is False:
            return "False"
        elif node.value is None:
            return "None"
        elif isinstance(node.value, str):
            return repr(node.value)
        else:
            return str(node.value)

    def emit_ListLiteral(self, node: ListLiteral) -> str:
        """Emit list literal."""
        elements = ", ".join(self.emit(elem) for elem in node.elements)
        return f"[{elements}]"

    def emit_Index(self, node: Index) -> str:
        """Emit index access."""
        obj = self.emit(node.obj)
        index = self.emit(node.index)
        return f"{obj}[{index}]"

    def emit_Input(self, node: Input) -> str:
        """Emit input expression."""
        prompt = self.emit(node.prompt)
        return f"input({prompt})"

    def emit_Length(self, node: Length) -> str:
        """Emit length expression."""
        obj = self.emit(node.obj)
        return f"len({obj})"

    def emit_IntCast(self, node: IntCast) -> str:
        """Emit int cast."""
        value = self.emit(node.value)
        return f"int({value})"

    def emit_StrCast(self, node: StrCast) -> str:
        """Emit str cast."""
        value = self.emit(node.value)
        return f"str({value})"

    def emit_Range(self, node: Range) -> str:
        """Emit range expression."""
        start = self.emit(node.start)
        end = self.emit(node.end)
        return f"range({start}, {end})"


def emit(ast: Program) -> str:
    """Emit Python code from AST."""
    emitter = PythonEmitter()
    return emitter.emit(ast)
