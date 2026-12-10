"""Тесты вычислителя констант и AST-трансформера."""

import pytest

from src.errors import ConfigSemanticError
from src.evaluator import evaluate_source

EXPECTED_ALPHA = 0.5
EXPECTED_BETA = 0.25
EXPECTED_SUM = 1.75
EXPECTED_DIFF = 0.75
EXPECTED_PROD = 3.0
EXPECTED_QUOT = 2.5
EXPECTED_MAX_PAIR = 4.5
EXPECTED_MIN_PAIR = 1.25
EXPECTED_MAX_ARRAY = 9.5
EXPECTED_MIN_ARRAY = 0.2
EXPECTED_COMPLEX = 11.0


def test_evaluate_constants_and_nested_arrays() -> None:
    """Проверяет сохранение чисел и вложенных массивов."""
    source = (
        "def alpha = 0.5\n"
        "def beta = .25\n"
        "def grid = ( (0.5, .25), (), ($alpha beta +$) )\n"
    )
    result = evaluate_source(source)
    assert result["alpha"] == pytest.approx(EXPECTED_ALPHA)
    assert result["beta"] == pytest.approx(EXPECTED_BETA)
    assert result["grid"] == [[EXPECTED_ALPHA, EXPECTED_BETA], [], [0.75]]


def test_evaluate_arithmetic_operations() -> None:
    """Проверяет операции сложения, вычитания, умножения и деления."""
    source = (
        "def base = 1.25\n"
        "def added = $base .5 +$\n"
        "def subbed = $base .5 -$\n"
        "def multed = $1.5 2.0 *$\n"
        "def divided = $5.0 2.0 /$\n"
    )
    result = evaluate_source(source)
    assert result["added"] == pytest.approx(EXPECTED_SUM)
    assert result["subbed"] == pytest.approx(EXPECTED_DIFF)
    assert result["multed"] == pytest.approx(EXPECTED_PROD)
    assert result["divided"] == pytest.approx(EXPECTED_QUOT)


def test_evaluate_max_and_min_functions() -> None:
    """Проверяет функции max() и min() для пар чисел и для массивов."""
    source = (
        "def scores = (1.5, 9.5, .2, 4.0)\n"
        "def maxPair = $1.25 4.5 max()$\n"
        "def minPair = $1.25 4.5 min()$\n"
        "def maxArr = $scores max()$\n"
        "def minArr = $scores min()$\n"
    )
    result = evaluate_source(source)
    assert result["maxPair"] == pytest.approx(EXPECTED_MAX_PAIR)
    assert result["minPair"] == pytest.approx(EXPECTED_MIN_PAIR)
    assert result["maxArr"] == pytest.approx(EXPECTED_MAX_ARRAY)
    assert result["minArr"] == pytest.approx(EXPECTED_MIN_ARRAY)


def test_evaluate_complex_postfix_expression() -> None:
    """Проверяет вычисление многошагового постфиксного выражения."""
    source = (
        "def a = 2.0\n"
        "def b = 3.0\n"
        "def c = 5.0\n"
        "def res = $a b * c + 2.0 10.0 min() 2.0 - +$\n"
    )
    result = evaluate_source(source)
    assert result["res"] == pytest.approx(EXPECTED_COMPLEX)


@pytest.mark.parametrize(
    "source",
    [
        "def x = $unknown 1.0 +$",
        "def x = 1.0\ndef x = 2.0",
        "def x = $1.0 0.0 /$",
        "def x = $1.0 +$",
        "def x = $1.0 2.0$",
        "def empty = ()\ndef x = $empty max()$",
        "def arr = (1.0, 2.0)\ndef x = $arr 1.0 +$",
        "def nested = ((1.0, 2.0))\ndef x = $nested min()$",
    ],
)
def test_evaluate_semantic_errors(source: str) -> None:
    """Проверяет выброс ConfigSemanticError при ошибках вычисления."""
    with pytest.raises(ConfigSemanticError):
        evaluate_source(source)
