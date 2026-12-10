"""Расширенные тесты всех конструкций языка Варианта №15 и обработки ошибок."""

from pathlib import Path
import subprocess
import sys
import tomllib

import pytest

from src.cli import EXIT_ERROR, EXIT_OK
from src.errors import ConfigSemanticError, ConfigSyntaxError
from src.evaluator import evaluate_source
from src.toml_generator import translate_source

EXPECTED_ZERO = 0.0
EXPECTED_LEADING_ZERO = 0.5
EXPECTED_NO_INT_PART = 0.001
EXPECTED_LARGE = 1234.5678
EXPECTED_SUB_ORDER = 7.5
EXPECTED_DIV_ORDER = 4.0
EXPECTED_SINGLE_EXTREMA = 3.25
EXPECTED_CHAINED = 15.0
EXPECTED_NAME_MAX = 2.0
EXPECTED_NAME_MIN = 5.0
EXPECTED_MAX_MIN_RES = 5.0
EXPECTED_NESTED_RESULT = [[[0.1, 0.2], []], [0.3], [0.5, 1.0]]
EXPECTED_UNNAMED_SINGLE = 2.5
EXPECTED_UNNAMED_MULTI = [0.5, [1.0, 2.0]]


def test_comments_everywhere() -> None:
    """Проверяет многострочные и встроенные комментарии между токенами."""
    source = (
        "/**/\n"
        "/* Комментарий со * и / внутри */\n"
        "def /* имя */ val /* равно */ = /* число */ .5\n"
        "def arr = ( /* первый */ 1.0, /* второй */ $val /* + */ 1.5 +$ )\n"
        "/* завершающий комментарий */"
    )
    parsed = tomllib.loads(translate_source(source))
    assert parsed["val"] == pytest.approx(EXPECTED_LEADING_ZERO)
    assert parsed["arr"] == [1.0, 2.0]


def test_number_formats() -> None:
    """Проверяет все допустимые формы записи чисел формата \\d*\\.\\d+."""
    source = (
        "def zero = 0.0\n"
        "def leading = 00.5\n"
        "def frac = .001\n"
        "def large = 1234.5678\n"
    )
    parsed = tomllib.loads(translate_source(source))
    assert parsed["zero"] == pytest.approx(EXPECTED_ZERO)
    assert parsed["leading"] == pytest.approx(EXPECTED_LEADING_ZERO)
    assert parsed["frac"] == pytest.approx(EXPECTED_NO_INT_PART)
    assert parsed["large"] == pytest.approx(EXPECTED_LARGE)


def test_names_including_max_and_min_identifiers() -> None:
    """Проверяет имена разного регистра, default и max/min без скобок."""
    source = (
        "def max = 2.0\n"
        "def min = 5.0\n"
        "def default = 1.0\n"
        "def MixedCaseName = $max min max()$\n"
    )
    parsed = tomllib.loads(translate_source(source))
    assert parsed["max"] == pytest.approx(EXPECTED_NAME_MAX)
    assert parsed["min"] == pytest.approx(EXPECTED_NAME_MIN)
    assert parsed["default"] == pytest.approx(1.0)
    assert parsed["MixedCaseName"] == pytest.approx(EXPECTED_MAX_MIN_RES)


def test_deep_nested_arrays_and_array_substitution() -> None:
    """Проверяет глубокую вложенность массивов и подстановку массива."""
    source = (
        "def pair = (0.5, 1.0)\n"
        "def nested = ( ((0.1, .2), ()), (0.3), $pair$ )\n"
    )
    parsed = tomllib.loads(translate_source(source))
    assert parsed["nested"] == EXPECTED_NESTED_RESULT


def test_non_commutative_operations_order() -> None:
    """Проверяет правильный порядок операндов для вычитания и деления."""
    source = (
        "def subRes = $10.0 2.5 -$\n"
        "def divRes = $12.0 3.0 /$\n"
    )
    parsed = tomllib.loads(translate_source(source))
    assert parsed["subRes"] == pytest.approx(EXPECTED_SUB_ORDER)
    assert parsed["divRes"] == pytest.approx(EXPECTED_DIV_ORDER)


def test_extrema_single_element_array_and_chaining() -> None:
    """Проверяет max()/min() на массиве из одного элемента и цепочку def."""
    source = (
        "def single = (3.25)\n"
        "def maxSingle = $single max()$\n"
        "def minSingle = $single min()$\n"
        "def stepA = 2.0\n"
        "def stepB = $stepA 3.0 +$\n"
        "def stepC = $stepB 3.0 *$\n"
    )
    parsed = tomllib.loads(translate_source(source))
    assert parsed["maxSingle"] == pytest.approx(EXPECTED_SINGLE_EXTREMA)
    assert parsed["minSingle"] == pytest.approx(EXPECTED_SINGLE_EXTREMA)
    assert parsed["stepC"] == pytest.approx(EXPECTED_CHAINED)


def test_unnamed_root_values_in_toml() -> None:
    """Проверяет трансляцию одиночного и нескольких корневых значений."""
    single_toml = translate_source("$1.0 1.5 +$")
    assert tomllib.loads(single_toml)["value"] == pytest.approx(
        EXPECTED_UNNAMED_SINGLE
    )
    multi_toml = translate_source("0.5 (1.0, 2.0)")
    assert tomllib.loads(multi_toml)["values"] == EXPECTED_UNNAMED_MULTI


@pytest.mark.parametrize(
    "invalid_source",
    [
        "def x = 1",
        "def x = 1.",
        "def x = -1.5",
        "def x = +1.5",
        "def x = 1.5e2",
        "def a1 = 1.0",
        "def a_b = 1.0",
        "def _a = 1.0",
        "def def = 1.0",
        "def arr = (1.0, )",
        "def arr = (1.0 2.0)",
        "def x 1.0",
        "def x = $$",
        "/* незакрытый",
    ],
)
def test_comprehensive_syntax_errors(invalid_source: str) -> None:
    """Проверяет выявление всех категорий синтаксических ошибок."""
    with pytest.raises(ConfigSyntaxError):
        evaluate_source(invalid_source)


@pytest.mark.parametrize(
    "invalid_source",
    [
        "def x = $y 1.0 +$\ndef y = 2.0",
        "def x = $x 1.0 +$",
        "def x = $1.0 1.0 1.0 - /$",
        "def x = $max()$",
        "def x = $1.0 min()$",
        "def x = $1.0 2.0 3.0 +$",
        "def a = (1.0, 2.0)\ndef x = $a 2.0 *$",
        "def a = (1.0, 2.0)\ndef x = $1.0 a max()$",
        "def empty = ()\ndef x = $empty min()$",
    ],
)
def test_comprehensive_semantic_errors(invalid_source: str) -> None:
    """Проверяет выявление всех категорий семантических ошибок."""
    with pytest.raises(ConfigSemanticError):
        evaluate_source(invalid_source)


def test_cli_subprocess_end_to_end(tmp_path: Path) -> None:
    """Проверяет сквозной запуск CLI как отдельного процесса Python."""
    cfg = tmp_path / "e2e.cfg"
    cfg.write_text(
        "/* E2E тест */\n"
        "def vals = (1.5, 4.5, 2.5)\n"
        "def span = $vals max() vals min() -$\n",
        encoding="utf-8",
    )
    proc = subprocess.run(
        [sys.executable, "-m", "src.cli", "-i", str(cfg)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == EXIT_OK
    assert proc.stderr == ""
    parsed = tomllib.loads(proc.stdout)
    assert parsed["vals"] == [1.5, 4.5, 2.5]
    assert parsed["span"] == pytest.approx(3.0)


def test_cli_subprocess_error_exit_code(tmp_path: Path) -> None:
    """Проверяет ненулевой код возврата CLI при ошибке в файле."""
    cfg = tmp_path / "bad.cfg"
    cfg.write_text("def broken = $missing 1.0 +$\n", encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "src.cli", "--input", str(cfg)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == EXIT_ERROR
    assert proc.stdout == ""
    assert "missing" in proc.stderr
