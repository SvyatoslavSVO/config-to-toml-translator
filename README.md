# Config to TOML Translator (Вариант №15)

## Общее описание

CLI-инструмент на языке Python для трансляции файлов на учебном
конфигурационном языке (Вариант №15, курс «Конфигурационное управление») в
формат TOML с выводом результата в стандартный поток вывода (`stdout`).

Синтаксический разбор реализован с использованием специализированного
инструмента `lark` (LALR-парсер + `Transformer`). Все синтаксические и
семантические ошибки выявляются на этапе трансляции с выводом диагностических
сообщений в `stderr` и возвратом ненулевого кода завершения.

### Синтаксис входного языка

- Многострочные комментарии: `/* комментарий */`
- Числа: `\d*\.\d+` (например, `0.5`, `.25`, `12.34`)
- Массивы (включая пустые и вложенные): `( значение, значение, ... )`
- Имена: `[a-zA-Z]+` (ключевое слово `def` зарезервировано)
- Объявление константы на этапе трансляции: `def имя = значение`
- Вычисление константного выражения (постфиксная запись / RPN): `$ ... $`
- Операции и функции в постфиксных выражениях:
  - бинарные операции: `+`, `-`, `*`, `/` (с проверкой деления на ноль);
  - функции `max()` и `min()` (принимают два числа или непустой массив чисел).

## Описание всех функций и настроек

### Архитектура и модули (`src/`)

- `src/grammar.lark` — формальная EBNF-грамматика учебного конфигурационного
  языка для `lark`.
- `src/errors.py` — иерархия исключений:
  - `ConfigTranslatorError` — базовое исключение транслятора;
  - `ConfigSyntaxError` — синтаксическая ошибка с указанием строки и столбца;
  - `ConfigSemanticError` — семантическая ошибка вычисления (неизвестная
    константа, повторное объявление, деление на ноль, неверный тип или число
    операндов в стеке).
- `src/parser.py`:
  - `create_parser()` — создает LALR-парсер `lark` из `grammar.lark`;
  - `parse_config(text)` — разбирает текст в дерево разбора `Tree`.
- `src/evaluator.py`:
  - `ConfigTransformer` — наследник `lark.Transformer`, хранит таблицу
    объявленных констант, вычисляет постфиксные выражения на стеке и
    подставляет значения в массивы и последующие константы;
  - `evaluate_config(tree)` / `evaluate_source(text)` — возвращают словарь
    вычисленных значений конфигурации.
- `src/toml_generator.py`:
  - `dump_toml(data)` — сериализует вычисленный словарь в валидный TOML;
  - `translate_source(text)` — выполняет полный цикл разбора, вычисления и
    генерации TOML.
- `src/cli.py`:
  - `build_arg_parser()` — настраивает аргументы командной строки;
  - `main(argv)` — точка входа CLI (код возврата `0` при успехе, `1` при
    ошибке).

### Настройки и ключи CLI

| Ключ | Обязательность | Описание |
| --- | --- | --- |
| `-i`, `--input` | Обязательный | Путь к входному файлу (UTF-8 / UTF-8 BOM). |
| `-h`, `--help` | Опциональный | Вывод справки по аргументам CLI. |

## Команды для сборки, установки и запуска тестов

### Windows (PowerShell)

Установка зависимостей:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Запуск транслятора и тестов через скрипт `run.bat`:

```powershell
.\run.bat -i examples\physics_engine.cfg
.\run.bat test
```

Прямой запуск через Python:

```powershell
python -m src.cli -i examples\physics_engine.cfg
python -m pytest -v
```

### Linux / macOS

Установка зависимостей:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Запуск транслятора и тестов через скрипт `run.sh`:

```bash
chmod +x run.sh
./run.sh -i examples/physics_engine.cfg
./run.sh test
```

## Примеры использования

В папке `examples/` приведены 3 конфигурации из разных предметных областей.

### 1. Физический движок (`examples/physics_engine.cfg`)

Команда запуска:

```powershell
.\run.bat -i examples\physics_engine.cfg
```

Результат в `stdout` (TOML):

```toml
gravity = 9.81
timeStep = 0.016
subSteps = 4.0
effectiveDt = 0.004
frictionValues = [0.15, 0.45, 0.85, 0.3]
maxFriction = 0.85
minFriction = 0.15
avgFrictionBound = 0.5
restitution = 0.65
damping = 0.034999999999999996
materialMatrix = [[0.15, 0.65], [0.45, 0.325], [0.85, 0.034999999999999996]]
maxAcceleration = 34.335
```

### 2. Пайплайн машинного обучения (`examples/ml_pipeline.cfg`)

Команда запуска:

```powershell
.\run.bat -i examples\ml_pipeline.cfg
```

Результат в `stdout` (TOML):

```toml
baseLr = 0.001
warmupFactor = 0.25
warmupLr = 0.00025
decayRates = [0.95, 0.9, 0.85, 0.8]
slowestDecay = 0.95
fastestDecay = 0.8
weightDecay = 0.0005
gradClipLimit = 2.5
effectiveLr = 0.00095
layerDropouts = [[0.1, 0.15], [0.2, 0.25], [0.30000000000000004, 0.5]]
```

### 3. Финансовый симулятор портфеля (`examples/finance_simulator.cfg`)

Команда запуска:

```powershell
.\run.bat -i examples\finance_simulator.cfg
```

Результат в `stdout` (TOML):

```toml
equityShare = 0.6
bondShare = 0.3
cashShare = 0.10000000000000003
annualReturns = [0.12, 0.055, 0.035, 0.08]
peakReturn = 0.12
floorReturn = 0.035
spreadReturn = 0.08499999999999999
brokerFee = 0.0025
taxRate = 0.13
netPeakReturn = 0.102225
riskScenarios = [[0.6, 0.12], [0.3, 0.035], [0.10000000000000003, 0.08499999999999999]]
```
