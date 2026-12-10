"""Тесты генератора TOML и CLI-приложения."""

from pathlib import Path
import tomllib

import pytest

from src.cli import EXIT_ERROR, EXIT_OK, main
from src.toml_generator import dump_toml, translate_source

EXPECTED_RATE = 0.75
EXPECTED_SCALED = 1.5
EXPECTED_MATRIX = [[0.1, 0.2], [], [1.5]]


def test_dump_toml_empty() -> None:
    """Проверяет сериализацию пустой конфигурации."""
    assert dump_toml({}) == ""


def test_translate_source_valid_toml() -> None:
    """Проверяет генерацию валидного TOML, разбираемого tomllib."""
    source = (
        "/* Конфигурация */\n"
        "def rate = .75\n"
        "def scaled = $rate 2.0 *$\n"
        "def matrix = ( (0.1, 0.2), (), ($scaled$) )\n"
    )
    toml_text = translate_source(source)
    parsed = tomllib.loads(toml_text)
    assert parsed["rate"] == pytest.approx(EXPECTED_RATE)
    assert parsed["scaled"] == pytest.approx(EXPECTED_SCALED)
    assert parsed["matrix"] == EXPECTED_MATRIX


def test_cli_success(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверяет успешную работу CLI с выводом TOML в stdout."""
    config_file = tmp_path / "sample.cfg"
    config_file.write_text(
        "def base = 0.5\ndef total = $base 1.0 +$\n",
        encoding="utf-8",
    )
    exit_code = main(["-i", str(config_file)])
    captured = capsys.readouterr()
    assert exit_code == EXIT_OK
    assert captured.err == ""
    parsed = tomllib.loads(captured.out)
    assert parsed["total"] == pytest.approx(EXPECTED_SCALED)


def test_cli_missing_file(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверяет возврат кода ошибки при отсутствующем входном файле."""
    missing = tmp_path / "does_not_exist.cfg"
    exit_code = main(["--input", str(missing)])
    captured = capsys.readouterr()
    assert exit_code == EXIT_ERROR
    assert captured.out == ""
    assert "Ошибка чтения файла" in captured.err


def test_cli_syntax_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверяет обработку синтаксической ошибки в CLI."""
    bad_file = tmp_path / "bad_syntax.cfg"
    bad_file.write_text("def x = 123\n", encoding="utf-8")
    exit_code = main(["-i", str(bad_file)])
    captured = capsys.readouterr()
    assert exit_code == EXIT_ERROR
    assert captured.out == ""
    assert "Ошибка трансляции" in captured.err


def test_cli_semantic_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверяет обработку семантической ошибки в CLI."""
    bad_file = tmp_path / "bad_semantic.cfg"
    bad_file.write_text("def x = $1.0 0.0 /$\n", encoding="utf-8")
    exit_code = main(["-i", str(bad_file)])
    captured = capsys.readouterr()
    assert exit_code == EXIT_ERROR
    assert captured.out == ""
    assert "Деление на ноль" in captured.err
