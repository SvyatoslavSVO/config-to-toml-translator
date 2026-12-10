"""Интеграционные тесты для примеров конфигураций из папки examples/."""

from pathlib import Path
import tomllib

import pytest

from src.cli import EXIT_OK, main

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"

EXPECTED_EFFECTIVE_DT = 0.004
EXPECTED_MAX_ACCEL = 34.335
EXPECTED_WARMUP_LR = 0.00025
EXPECTED_GRAD_CLIP = 2.5
EXPECTED_CASH_SHARE = 0.1
EXPECTED_NET_PEAK = 0.102225


def _run_example_cli(
    filename: str,
    capsys: pytest.CaptureFixture[str],
) -> dict[str, object]:
    """Запускает CLI для указанного файла примера и разбирает TOML."""
    example_path = EXAMPLES_DIR / filename
    exit_code = main(["-i", str(example_path)])
    captured = capsys.readouterr()
    assert exit_code == EXIT_OK
    assert captured.err == ""
    return tomllib.loads(captured.out)


def test_physics_engine_example(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет трансляцию примера конфигурации физического движка."""
    parsed = _run_example_cli("physics_engine.cfg", capsys)
    assert parsed["effectiveDt"] == pytest.approx(EXPECTED_EFFECTIVE_DT)
    assert parsed["maxAcceleration"] == pytest.approx(EXPECTED_MAX_ACCEL)
    assert isinstance(parsed["materialMatrix"], list)


def test_ml_pipeline_example(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет трансляцию примера конфигурации ML-пайплайна."""
    parsed = _run_example_cli("ml_pipeline.cfg", capsys)
    assert parsed["warmupLr"] == pytest.approx(EXPECTED_WARMUP_LR)
    assert parsed["gradClipLimit"] == pytest.approx(EXPECTED_GRAD_CLIP)
    assert isinstance(parsed["layerDropouts"], list)


def test_finance_simulator_example(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверяет трансляцию примера конфигурации финансового симулятора."""
    parsed = _run_example_cli("finance_simulator.cfg", capsys)
    assert parsed["cashShare"] == pytest.approx(EXPECTED_CASH_SHARE)
    assert parsed["netPeakReturn"] == pytest.approx(EXPECTED_NET_PEAK)
    assert isinstance(parsed["riskScenarios"], list)
