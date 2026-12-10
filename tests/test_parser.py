"""Базовые тесты синтаксического анализатора на базе Lark."""

import pytest

from src.errors import ConfigSyntaxError
from src.parser import parse_config

EXPECTED_SINGLE_STATEMENT = 1
EXPECTED_TWO_STATEMENTS = 2
EXPECTED_EMPTY_STATEMENTS = 0


def test_parse_multiline_comment_only() -> None:
    """Проверяет игнорирование многострочного комментария."""
    source = "/*\nЭто многострочный\nкомментарий\n*/"
    tree = parse_config(source)
    assert len(tree.children) == EXPECTED_EMPTY_STATEMENTS


def test_parse_numbers_and_const_decl() -> None:
    """Проверяет разбор объявлений констант с дробными числами."""
    source = "def alpha = 0.5\ndef beta = .25\n"
    tree = parse_config(source)
    assert len(tree.children) == EXPECTED_TWO_STATEMENTS
    assert tree.children[0].data == "const_decl"
    assert tree.children[1].data == "const_decl"


def test_parse_nested_arrays() -> None:
    """Проверяет разбор вложенных и пустых массивов."""
    source = "def matrix = ( (0.1, .2), (), (3.14) )"
    tree = parse_config(source)
    assert len(tree.children) == EXPECTED_SINGLE_STATEMENT
    assert tree.children[0].data == "const_decl"


def test_parse_postfix_expression() -> None:
    """Проверяет разбор постфиксного выражения с операциями и функциями."""
    source = "def res = $alpha 1.5 + beta 2.0 * max() .5 - 3.0 / min()$"
    tree = parse_config(source)
    assert len(tree.children) == EXPECTED_SINGLE_STATEMENT
    expr_node = tree.children[0].children[1]
    assert expr_node.data == "const_expr"


@pytest.mark.parametrize(
    "invalid_source",
    [
        "def bad = 42",
        "def bad_name = 1.0",
        "def arr = (1.0, 2.0",
        "def expr = $1.0 2.0 +",
        "def emptyExpr = $$",
        "/* незакрытый комментарий",
    ],
)
def test_parse_syntax_errors(invalid_source: str) -> None:
    """Проверяет выброс ConfigSyntaxError при синтаксических ошибках."""
    with pytest.raises(ConfigSyntaxError):
        parse_config(invalid_source)
