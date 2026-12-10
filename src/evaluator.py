"""Вычислитель констант и AST-трансформер на базе Lark."""

from dataclasses import dataclass
from typing import Any, Callable, Union

from lark import Token, Transformer, Tree
from lark.exceptions import VisitError

from src.errors import ConfigSemanticError, ConfigTranslatorError
from src.parser import parse_config

CONFIG_VALUE = Union[float, list[Any]]
BINARY_OPERATION = Callable[[float, float], float]

MIN_UNARY_OPERANDS = 1
MIN_BINARY_OPERANDS = 2
EXPECTED_FINAL_STACK_SIZE = 1
ZERO_DIVISOR = 0.0
EMPTY_COLLECTION_SIZE = 0
SINGLE_UNNAMED_COUNT = 1

OP_ADD = "+"
OP_SUB = "-"
OP_MUL = "*"
OP_DIV = "/"
FUNC_MAX = "max()"
FUNC_MIN = "min()"


@dataclass(frozen=True)
class _ConstDeclItem:
    """Внутреннее представление объявленной константы."""

    name: str
    value: CONFIG_VALUE


@dataclass(frozen=True)
class _ExprToken:
    """Элемент постфиксного выражения для стекового вычислителя."""

    kind: str
    value: Any


def _safe_divide(left: float, right: float) -> float:
    """Выполняет деление с проверкой деления на ноль."""
    if right == ZERO_DIVISOR:
        raise ConfigSemanticError("Деление на ноль в константном выражении.")
    return left / right


BINARY_OPERATIONS: dict[str, BINARY_OPERATION] = {
    OP_ADD: lambda left, right: left + right,
    OP_SUB: lambda left, right: left - right,
    OP_MUL: lambda left, right: left * right,
    OP_DIV: _safe_divide,
}

EXTREMA_OPERATIONS: dict[str, Callable[[list[float]], float]] = {
    FUNC_MAX: max,
    FUNC_MIN: min,
}


def _ensure_number(value: Any, operation: str) -> float:
    """Проверяет, что операнд является числом, иначе бросает ошибку."""
    if not isinstance(value, float):
        raise ConfigSemanticError(
            f"Операция '{operation}' ожидает числовой операнд."
        )
    return value


def _apply_binary_op(stack: list[CONFIG_VALUE], operation: str) -> None:
    """Выполняет бинарную арифметическую операцию над вершиной стека."""
    if len(stack) < MIN_BINARY_OPERANDS:
        raise ConfigSemanticError(
            f"Недостаточно операндов для операции '{operation}'."
        )
    right = _ensure_number(stack.pop(), operation)
    left = _ensure_number(stack.pop(), operation)
    result = BINARY_OPERATIONS[operation](left, right)
    stack.append(result)


def _extract_numeric_list(values: list[Any], operation: str) -> list[float]:
    """Проверяет, что массив не пуст и содержит только числа."""
    if len(values) == EMPTY_COLLECTION_SIZE:
        raise ConfigSemanticError(
            f"Функция '{operation}' не может применяться к пустому массиву."
        )
    return [_ensure_number(item, operation) for item in values]


def _apply_extrema_func(stack: list[CONFIG_VALUE], func_name: str) -> None:
    """Выполняет max() или min() для массива или двух чисел со стека."""
    if len(stack) < MIN_UNARY_OPERANDS:
        raise ConfigSemanticError(
            f"Недостаточно операндов для функции '{func_name}'."
        )
    top = stack.pop()
    if isinstance(top, list):
        numbers = _extract_numeric_list(top, func_name)
        stack.append(EXTREMA_OPERATIONS[func_name](numbers))
        return
    if len(stack) < MIN_UNARY_OPERANDS:
        raise ConfigSemanticError(
            f"Функция '{func_name}' требует массив или два числа."
        )
    right = _ensure_number(top, func_name)
    left = _ensure_number(stack.pop(), func_name)
    stack.append(EXTREMA_OPERATIONS[func_name]([left, right]))


def _evaluate_rpn(
    tokens: list[_ExprToken],
    constants: dict[str, CONFIG_VALUE],
) -> CONFIG_VALUE:
    """Вычисляет постфиксное выражение на стеке и возвращает результат."""
    stack: list[CONFIG_VALUE] = []
    for item in tokens:
        if item.kind == "number":
            stack.append(item.value)
        elif item.kind == "name":
            if item.value not in constants:
                raise ConfigSemanticError(
                    f"Неизвестная константа '{item.value}'."
                )
            stack.append(constants[item.value])
        elif item.kind == "op":
            _apply_binary_op(stack, item.value)
        elif item.kind == "func":
            _apply_extrema_func(stack, item.value)
    if len(stack) != EXPECTED_FINAL_STACK_SIZE:
        raise ConfigSemanticError(
            "Некорректное постфиксное выражение: "
            f"в стеке осталось элементов: {len(stack)}."
        )
    return stack[0]


class ConfigTransformer(Transformer[Token, Any]):
    """Трансформер дерева разбора Lark в вычисленный словарь конфигурации."""

    def __init__(self) -> None:
        """Инициализирует пустую таблицу объявленных констант."""
        super().__init__()
        self._constants: dict[str, CONFIG_VALUE] = {}

    def number(self, items: list[Token]) -> float:
        """Преобразует токен числа в float."""
        return float(str(items[0]))

    def array(self, items: list[CONFIG_VALUE]) -> list[CONFIG_VALUE]:
        """Преобразует узел массива в список Python."""
        return list(items)

    def expr_number(self, items: list[Token]) -> _ExprToken:
        """Создает числовой элемент постфиксного выражения."""
        return _ExprToken("number", float(str(items[0])))

    def expr_name(self, items: list[Token]) -> _ExprToken:
        """Создает ссылочный элемент имени константы."""
        return _ExprToken("name", str(items[0]))

    def expr_add(self, _items: list[Token]) -> _ExprToken:
        """Создает оператор сложения."""
        return _ExprToken("op", OP_ADD)

    def expr_sub(self, _items: list[Token]) -> _ExprToken:
        """Создает оператор вычитания."""
        return _ExprToken("op", OP_SUB)

    def expr_mul(self, _items: list[Token]) -> _ExprToken:
        """Создает оператор умножения."""
        return _ExprToken("op", OP_MUL)

    def expr_div(self, _items: list[Token]) -> _ExprToken:
        """Создает оператор деления."""
        return _ExprToken("op", OP_DIV)

    def expr_max(self, _items: list[Token]) -> _ExprToken:
        """Создает вызов функции max()."""
        return _ExprToken("func", FUNC_MAX)

    def expr_min(self, _items: list[Token]) -> _ExprToken:
        """Создает вызов функции min()."""
        return _ExprToken("func", FUNC_MIN)

    def const_expr(self, items: list[_ExprToken]) -> CONFIG_VALUE:
        """Вычисляет постфиксное выражение с использованием констант."""
        return _evaluate_rpn(items, self._constants)

    def const_decl(self, items: list[Any]) -> _ConstDeclItem:
        """Регистрирует объявление константы в таблице символов."""
        name = str(items[0])
        value: CONFIG_VALUE = items[1]
        if name in self._constants:
            raise ConfigSemanticError(
                f"Повторное объявление константы '{name}'."
            )
        self._constants[name] = value
        return _ConstDeclItem(name=name, value=value)

    def start(self, items: list[Any]) -> dict[str, CONFIG_VALUE]:
        """Собирает итоговый словарь конфигурации из всех инструкций."""
        result: dict[str, CONFIG_VALUE] = {}
        unnamed: list[CONFIG_VALUE] = []
        for item in items:
            if isinstance(item, _ConstDeclItem):
                result[item.name] = item.value
            else:
                unnamed.append(item)
        if len(unnamed) == SINGLE_UNNAMED_COUNT:
            result["value"] = unnamed[0]
        elif len(unnamed) > SINGLE_UNNAMED_COUNT:
            result["values"] = unnamed
        return result


def evaluate_config(tree: Tree[Token]) -> dict[str, CONFIG_VALUE]:
    """Выполняет трансформацию и вычисление дерева разбора Lark."""
    transformer = ConfigTransformer()
    try:
        return transformer.transform(tree)
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigTranslatorError):
            raise exc.orig_exc from exc
        raise ConfigSemanticError(f"Ошибка вычисления: {exc.orig_exc}") from exc


def evaluate_source(text: str) -> dict[str, CONFIG_VALUE]:
    """Выполняет разбор и вычисление конфигурации из исходного текста."""
    tree = parse_config(text)
    return evaluate_config(tree)
