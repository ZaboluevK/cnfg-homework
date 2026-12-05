"""Parse the language with Lark's LALR syntax analyzer."""

from functools import lru_cache
from pathlib import Path

from lark import Lark, UnexpectedInput


class ConfigError(ValueError):
    """Represent a syntax or semantic error in the input configuration."""


@lru_cache(maxsize=1)
def get_parser():
    """Build and cache the analyzer from the bundled grammar file."""
    path = Path(__file__).with_name("grammar.lark")
    grammar = path.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr", propagate_positions=True,
                maybe_placeholders=False)


def parse(source):
    """Return a syntax tree or raise an error with a source position."""
    try:
        return get_parser().parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source).rstrip()
        message = (f"Syntax error at line {error.line}, "
                   f"column {error.column}:\n{context}")
        raise ConfigError(message) from error
