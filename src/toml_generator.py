"""Генератор формата TOML из вычисленной структуры конфигурации."""

import math

from src.evaluator import CONFIG_VALUE, evaluate_source

ZERO_VALUE = 0.0


def _format_float(value: float) -> str:
    """Форматирует число с плавающей точкой в валидный литерал TOML."""
    if math.isnan(value):
        return "nan"
    if math.isinf(value):
        return "-inf" if value < ZERO_VALUE else "inf"
    return repr(value)


def _format_value(value: CONFIG_VALUE) -> str:
    """Рекурсивно сериализует число или вложенный массив в синтаксис TOML."""
    if isinstance(value, list):
        formatted_items = [_format_value(item) for item in value]
        return f"[{', '.join(formatted_items)}]"
    return _format_float(value)


def dump_toml(data: dict[str, CONFIG_VALUE]) -> str:
    """Преобразует словарь конфигурации в текст формата TOML."""
    lines = [
        f"{key} = {_format_value(value)}"
        for key, value in data.items()
    ]
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def translate_source(text: str) -> str:
    """Транслирует исходный текст учебного языка в формат TOML."""
    evaluated = evaluate_source(text)
    return dump_toml(evaluated)
