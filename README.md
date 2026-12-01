# Транслятор Java в Python

Учебный компилятор (транслятор) исходного кода Java в Python, построенный по классической пятиэтапной архитектуре:

1. **Этап 1 — Лексический анализатор (`Lexer`)** — реализован
2. **Этап 2 — Синтаксический анализатор (`Parser` + `AST`)** — реализован
3. **Этап 3 — Семантический анализатор (`SemanticAnalyzer`)** — реализован
4. **Этап 4 — Генератор промежуточного представления (`IR`)** — реализован
5. **Этап 5 — Генератор кода Python (`PythonCodeGenerator`)** — реализован

Подробная архитектура этапов 2–5 описана в [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md).

## Структура проекта

```text
.
├── src/
│   ├── __init__.py
│   ├── token.py             # Token, TokenType, Position
│   ├── character_stream.py  # Поток символов с отслеживанием line:column
│   ├── lexer.py             # Этап 1: лексический анализатор и ErrorHandler
│   ├── ast_nodes.py         # Этап 2: узлы AST, сериализация и форматирование
│   ├── parser.py            # Этап 2: парсер рекурсивного спуска с восстановлением
│   ├── semantic.py          # Этап 3: таблица символов, типы и проверки семантики
│   ├── ir_nodes.py          # Этап 4: узлы промежуточного представления (IR)
│   ├── ir_generator.py      # Этап 4: понижение AST в нормализованный IR
│   └── codegen.py           # Этап 5: генератор исполняемого Python-кода
├── tests/
│   ├── test_token.py
│   ├── test_character_stream.py
│   ├── test_delimiters.py
│   ├── test_error_handling.py
│   ├── test_parser.py
│   ├── test_semantic.py
│   ├── test_ir.py
│   ├── test_codegen.py
│   └── test_pipeline.py
├── examples/
│   ├── sample.java          # Валидная Java-программа для полного прогона
│   ├── comprehensive.java   # Набор конструкций Java для лексера
│   └── errors.java          # Файл с преднамеренными лексическими ошибками
├── docs/
│   └── IMPLEMENTATION_PLAN.md
├── java_translator.py       # Единый CLI для этапов lex / parse / semantic / ir / python
└── java_tokenize.py         # CLI для лексического анализатора
```

## Возможности реализованных этапов

### Этап 1: Лексический анализ (`src/lexer.py`)
- Распознавание 50 ключевых слов Java, идентификаторов, разделителей и всех операторов (с принципом максимального захвата `>>>=`).
- Числовые литералы (`int`, `long`, `float`, `double`, hex, binary, octal, разделители `_`), строки и символы (escape и `\uXXXX`), `true`/`false`/`null`.
- Пропуск пробелов и комментариев (`//`, `/* */`), сбор лексических ошибок с позициями.

### Этап 2: Синтаксический анализ (`src/parser.py`, `src/ast_nodes.py`)
- Построение AST: `package`, `import`, классы, интерфейсы, `enum`, вложенные типы, поля, конструкторы, методы, аннотации и обобщённые типы (включая расщепление `>>`/`>>>`).
- Инструкции: `if`/`else`, `while`, `do-while`, `for`, `for-each`, `switch`/`case`/`default`, `try`/`catch`/`finally`, `return`, `break`, `continue`, `throw`, `assert`, `synchronized`.
- Выражения с приоритетами операторов Java, приведением типов `(Type) expr`, `new`, массивами и `instanceof`.
- Восстановление после синтаксических ошибок (panic-mode synchronization) и сбор всех ошибок.

### Этап 3: Семантический анализ (`src/semantic.py`)
- Двухпроходный анализ: регистрация типов/сигнатур → проверка тел методов и выражений.
- Иерархическая таблица символов (`global` → `class` → `method` → `block`/`loop`/`switch`) и предзагруженные базовые типы Java (`Object`, `String`, `System`, `Math`, `List`, `ArrayList`, `Exception`, `Runnable`).
- Вывод типов выражений (аннотирование `Expr.resolved_type`) и проверка совместимости типов, перегрузки методов/конструкторов, неизменяемости `final`, `static`-контекста, `break`/`continue`, `return`-путей и циклического наследования.

### Этап 4: Генератор промежуточного кода (`src/ir_nodes.py`, `src/ir_generator.py`)
- Преобразование типизированного AST в нормализованный `IRProgram`.
- Разрешение неявных обращений к полям и методам (`this.` / `ClassName.`), разведение перегрузок методов по сигнатурам (`add__int_int`, `add__double_double`).
- Понижение `++`/`--` (в т.ч. постфиксного через временные переменные `_tN`), составного присваивания (`+=`, `-=`), циклов `for`, явная маркировка строковой конкатенации и целочисленного деления.

### Этап 5: Генератор кода Python (`src/codegen.py`)
- Генерация чистого и исполняемого кода Python 3 из `IRProgram`.
- Поддержка классов, наследования, `Enum`, конструкторов (включая перегрузку), `@staticmethod`, блоков `static_init` и точки входа `if __name__ == "__main__":`.
- Трансляция конструкций `if/elif/else`, `while`, `do-while`, `for` (с корректным `continue`), `for-each`, `switch` (в т.ч. fall-through), `try/except/finally`, `raise`, `assert`.
- Отображение стандартных API (`System.out.println`, `String.*`, `List`/`ArrayList`, `Math.*`, `array.length`), целочисленного деления и строковой конкатенации.

## Запуск CLI

Трансляция Java-файла в Python (по умолчанию этап `python`):
```bash
python3 java_translator.py -f examples/sample.java
python3 java_translator.py -f examples/sample.java -o sample.py && python3 sample.py
```

Выбор конкретного этапа и формата вывода:
```bash
python3 java_translator.py --stage lex -f examples/sample.java
python3 java_translator.py --stage parse --format json "class A { int x = 1 + 2; }"
python3 java_translator.py --stage semantic --errors-only -f examples/errors.java
python3 java_translator.py --stage ir -f examples/sample.java
python3 java_translator.py --stage python -f examples/sample.java
```

## Запуск тестов

Стандартный запуск через `unittest` (без внешних зависимостей):
```bash
python3 -m unittest discover -s tests -v
```
