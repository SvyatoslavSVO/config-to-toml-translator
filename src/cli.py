"""CLI-приложение для трансляции учебного конфигурационного языка в TOML."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from src.errors import ConfigTranslatorError
from src.toml_generator import translate_source

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="config-to-toml",
        description=(
            "Транслятор учебного конфигурационного языка (Вариант №15) в TOML."
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному файлу конфигурации.",
    )
    return parser


def _read_input_file(file_path: Path) -> str:
    """Читает содержимое входного файла конфигурации в кодировке UTF-8."""
    return file_path.read_text(encoding="utf-8-sig")


def main(argv: Optional[list[str]] = None) -> int:
    """Точка входа CLI: читает файл, выводит TOML в stdout, возвращает код."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    input_path = Path(args.input)

    try:
        source_text = _read_input_file(input_path)
        toml_output = translate_source(source_text)
    except OSError as exc:
        print(f"Ошибка чтения файла '{input_path}': {exc}", file=sys.stderr)
        return EXIT_ERROR
    except ConfigTranslatorError as exc:
        print(f"Ошибка трансляции: {exc}", file=sys.stderr)
        return EXIT_ERROR

    sys.stdout.write(toml_output)
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
