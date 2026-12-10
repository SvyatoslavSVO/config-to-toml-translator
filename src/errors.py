"""Исключения транслятора учебного конфигурационного языка."""

from typing import Optional


class ConfigTranslatorError(Exception):
    """Базовое исключение транслятора конфигурации."""


class ConfigSyntaxError(ConfigTranslatorError):
    """Исключение, возникающее при синтаксической ошибке во входном тексте."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        """Инициализирует ошибку с опциональными координатами в тексте."""
        self.line = line
        self.column = column
        location = self._format_location(line, column)
        full_message = f"{location}{message}" if location else message
        super().__init__(full_message)

    @staticmethod
    def _format_location(
        line: Optional[int],
        column: Optional[int],
    ) -> str:
        """Форматирует строку с номером строки и столбца ошибки."""
        if line is None:
            return ""
        if column is None:
            return f"Строка {line}: "
        return f"Строка {line}, столбец {column}: "


class ConfigSemanticError(ConfigTranslatorError):
    """Исключение, возникающее при семантической ошибке вычисления."""
