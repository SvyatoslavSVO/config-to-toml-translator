"""Модуль синтаксического разбора учебного конфигурационного языка."""

from pathlib import Path

from lark import Lark, Token, Tree
from lark.exceptions import (
    LarkError,
    UnexpectedCharacters,
    UnexpectedEOF,
    UnexpectedToken,
)

from src.errors import ConfigSyntaxError

GRAMMAR_FILENAME = "grammar.lark"


def _load_grammar() -> str:
    """Читает текст формальной грамматики из файла grammar.lark."""
    grammar_path = Path(__file__).resolve().parent / GRAMMAR_FILENAME
    return grammar_path.read_text(encoding="utf-8")


def create_parser() -> Lark:
    """Создает и возвращает настроенный LALR-парсер Lark."""
    grammar_text = _load_grammar()
    return Lark(grammar_text, parser="lalr")


_PARSER = create_parser()


def _format_syntax_error(exc: LarkError) -> ConfigSyntaxError:
    """Преобразует исключение Lark в понятную синтаксическую ошибку."""
    if isinstance(exc, UnexpectedCharacters):
        message = f"Неожиданный символ {exc.char!r}."
        return ConfigSyntaxError(message, line=exc.line, column=exc.column)
    if isinstance(exc, UnexpectedEOF):
        expected = ", ".join(sorted(exc.expected))
        message = f"Неожиданный конец файла. Ожидалось: {expected}."
        return ConfigSyntaxError(message, line=exc.line, column=exc.column)
    if isinstance(exc, UnexpectedToken):
        expected = ", ".join(sorted(exc.expected))
        message = (
            f"Неожиданный токен {str(exc.token)!r}. Ожидалось: {expected}."
        )
        return ConfigSyntaxError(message, line=exc.line, column=exc.column)
    return ConfigSyntaxError(f"Синтаксическая ошибка: {exc}")


def parse_config(text: str) -> Tree[Token]:
    """Выполняет синтаксический разбор текста и возвращает дерево разбора."""
    try:
        return _PARSER.parse(text)
    except LarkError as exc:
        raise _format_syntax_error(exc) from exc
