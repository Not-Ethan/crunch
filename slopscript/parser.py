"""SlopScript parser using Lark."""
from pathlib import Path
from lark import Lark
from lark.indenter import Indenter


class SlopIndenter(Indenter):
    NL_type = "_NL"
    OPEN_PAREN_types = ["LPAR", "LSQB"]
    CLOSE_PAREN_types = ["RPAR", "RSQB"]
    INDENT_type = "_INDENT"
    DEDENT_type = "_DEDENT"
    tab_len = 2


_grammar_path = Path(__file__).parent / "grammar.lark"
_parser = Lark(
    _grammar_path.read_text(),
    parser="earley",
    postlex=SlopIndenter(),
)


def parse(source: str):
    """Parse SlopScript source code and return parse tree."""
    # Ensure trailing newline
    if not source.endswith("\n"):
        source += "\n"
    return _parser.parse(source)
