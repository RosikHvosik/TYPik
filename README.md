# Транслятор Java в Python - Лексический анализатор

Лексический анализатор (Lexer) для транслятора Java в Python. Это первый этап компилятора, который преобразует исходный код Java в поток токенов.

> **Быстрый старт:** См. [QUICKSTART.md](QUICKSTART.md) для быстрого запуска и тестирования

## Статус проекта

✅ **Проект завершен и протестирован**
- 47 модульных тестов - все проходят
- CLI инструмент полностью функционален
- Все требования спецификации выполнены

## Возможности

- ✅ Распознавание всех ключевых слов Java (50 ключевых слов)
- ✅ Распознавание идентификаторов
- ✅ Распознавание числовых литералов (десятичные, шестнадцатеричные, двоичные, восьмеричные)
- ✅ Распознавание строковых и символьных литералов с escape-последовательностями
- ✅ Распознавание булевых и null литералов
- ✅ Распознавание всех операторов Java
- ✅ Распознавание разделителей
- ✅ Обработка комментариев (однострочных и многострочных)
- ✅ Обработка ошибок с подробными сообщениями
- ✅ Отслеживание позиций токенов (строка и столбец)

## Структура проекта

```
.
├── src/                    # Исходный код
│   ├── __init__.py
│   ├── token.py           # Базовые структуры данных (Token, TokenType, Position)
│   ├── character_stream.py # Управление потоком символов
│   └── lexer.py           # Лексический анализатор
├── tests/                  # Тесты
│   ├── __init__.py
│   ├── test_token.py      # Тесты для Token
│   ├── test_character_stream.py # Тесты для CharacterStream
│   ├── test_delimiters.py # Тесты для разделителей
│   └── test_error_handling.py # Тесты для обработки ошибок
├── java_tokenize.py       # CLI инструмент для токенизации
├── requirements.txt       # Зависимости Python
├── pytest.ini            # Конфигурация pytest
└── README.md             # Этот файл
```

## Установка

Установите зависимости:
```bash
pip3 install -r requirements.txt
```

Если pytest не установлен, тесты можно запустить напрямую:
```bash
python3 tests/test_token.py
```

## Использование CLI инструмента

### Базовое использование

Токенизация строки кода:
```bash
python3 java_tokenize.py "public class MyClass { }"
```

Токенизация файла:
```bash
python3 java_tokenize.py -f input.java
```

Чтение из stdin:
```bash
echo "int x = 5;" | python3 java_tokenize.py
```

### Форматы вывода

#### Текстовый формат (по умолчанию)

Краткий вывод:
```bash
python3 java_tokenize.py "int x = 5;"
```

Вывод:
```
KEYWORD('int')
IDENTIFIER('x')
OPERATOR('=')
INTEGER_LITERAL('5', 5)
DELIMITER(';')
EOF('')
```

Подробный вывод с позициями:
```bash
python3 java_tokenize.py --verbose "int x = 5;"
```

Вывод:
```
Исходный код (11 символов):
------------------------------------------------------------
int x = 5;
------------------------------------------------------------

Найдено токенов: 6
------------------------------------------------------------
KEYWORD('int') at 1:1
IDENTIFIER('x') at 1:5
OPERATOR('=') at 1:7
INTEGER_LITERAL('5', 5) at 1:9
DELIMITER(';') at 1:10
EOF('') at 1:11
```

#### JSON формат

Вывод в формате JSON:
```bash
python3 java_tokenize.py --format json "int x = 5;"
```

Вывод:
```json
{
  "tokens": [
    {
      "type": "KEYWORD",
      "lexeme": "int",
      "value": "int",
      "position": {
        "line": 1,
        "column": 1
      }
    },
    {
      "type": "IDENTIFIER",
      "lexeme": "x",
      "value": "x",
      "position": {
        "line": 1,
        "column": 5
      }
    },
    {
      "type": "OPERATOR",
      "lexeme": "=",
      "value": "=",
      "position": {
        "line": 1,
        "column": 7
      }
    },
    {
      "type": "INTEGER_LITERAL",
      "lexeme": "5",
      "value": 5,
      "position": {
        "line": 1,
        "column": 9
      }
    },
    {
      "type": "DELIMITER",
      "lexeme": ";",
      "value": ";",
      "position": {
        "line": 1,
        "column": 10
      }
    },
    {
      "type": "EOF",
      "lexeme": "",
      "value": null,
      "position": {
        "line": 1,
        "column": 11
      }
    }
  ],
  "token_count": 6,
  "source_length": 11
}
```

### Вывод только ошибок

Показать только ошибки лексического анализа:
```bash
python3 java_tokenize.py --errors-only "String s = \"unclosed;"
```

Вывод:
```
Ошибки лексического анализа:
  Lexical error at 1:12: Unterminated string literal
```

В формате JSON:
```bash
python3 java_tokenize.py --errors-only --format json "String s = \"unclosed;"
```

Вывод:
```json
{
  "errors": [
    "Lexical error at 1:12: Unterminated string literal"
  ],
  "error_count": 1
}
```

### Примеры использования

#### Пример 1: Простой класс Java

```bash
python3 java_tokenize.py "public class HelloWorld { }"
```

#### Пример 2: Метод с параметрами

```bash
python3 java_tokenize.py "public int add(int a, int b) { return a + b; }"
```

#### Пример 3: Различные литералы

```bash
python3 java_tokenize.py "int x = 42; double y = 3.14; String s = \"Hello\"; boolean b = true;"
```

#### Пример 4: Операторы

```bash
python3 java_tokenize.py "x += 5; y++; z = (a > b) ? a : b;"
```

#### Пример 5: Комментарии

```bash
python3 java_tokenize.py "// This is a comment
int x = 5; /* multi-line
comment */ int y = 10;"
```

#### Пример 6: Обработка ошибок

```bash
python3 java_tokenize.py --errors-only "String s = \"unterminated; char c = 'ab';"
```

#### Пример 7: Токенизация файла в JSON

```bash
python3 java_tokenize.py -f MyClass.java --format json > tokens.json
```

#### Пример 8: Подробный анализ с позициями

```bash
python3 java_tokenize.py --verbose -f input.java
```

### Опции командной строки

```
usage: java_tokenize.py [-h] [-f FILE] [--format {text,json}] [--errors-only] [-v] [code]

Лексический анализатор Java кода

positional arguments:
  code                  Исходный код Java для токенизации

options:
  -h, --help            show this help message and exit
  -f FILE, --file FILE  Файл с исходным кодом Java
  --format {text,json}  Формат вывода токенов (по умолчанию: text)
  --errors-only         Выводить только ошибки лексического анализа
  -v, --verbose         Подробный вывод с позициями токенов
```

## Использование как библиотеки

### Базовый пример

```python
from src.lexer import Lexer

# Создать лексер
source = "int x = 5;"
lexer = Lexer(source)

# Токенизировать
tokens = lexer.tokenize()

# Вывести токены
for token in tokens:
    print(token)

# Проверить ошибки
if lexer.has_errors():
    for error in lexer.get_errors():
        print(error)
```

### Работа с токенами

```python
from src.lexer import Lexer
from src.token import TokenType

source = "public class MyClass { }"
lexer = Lexer(source)
tokens = lexer.tokenize()

# Фильтрация токенов по типу
keywords = [t for t in tokens if t.type == TokenType.KEYWORD]
identifiers = [t for t in tokens if t.type == TokenType.IDENTIFIER]

# Доступ к свойствам токена
for token in tokens:
    print(f"Type: {token.type.name}")
    print(f"Lexeme: {token.lexeme}")
    print(f"Value: {token.value}")
    print(f"Position: {token.position.line}:{token.position.column}")
```

## Запуск тестов

Запустите все тесты:

```bash
pytest
```

Запустите тесты с подробным выводом:

```bash
pytest -v
```

Запустите конкретный тест:

```bash
pytest tests/test_error_handling.py -v
```

## Поддерживаемые возможности Java

### Ключевые слова (50)

abstract, assert, boolean, break, byte, case, catch, char, class, const, continue, default, do, double, else, enum, extends, final, finally, float, for, goto, if, implements, import, instanceof, int, interface, long, native, new, package, private, protected, public, return, short, static, strictfp, super, switch, synchronized, this, throw, throws, transient, try, void, volatile, while

### Литералы

- **Целочисленные**: `42`, `0xFF`, `0b1010`, `0777`, `100_000L`
- **С плавающей точкой**: `3.14`, `2.5e10`, `1.0f`, `.5`
- **Строковые**: `"Hello"`, `"Line\nBreak"`, `"Unicode: \u0041"`
- **Символьные**: `'a'`, `'\n'`, `'\u0041'`
- **Булевы**: `true`, `false`
- **Null**: `null`

### Операторы

- **Арифметические**: `+`, `-`, `*`, `/`, `%`, `++`, `--`
- **Сравнения**: `==`, `!=`, `<`, `>`, `<=`, `>=`
- **Логические**: `&&`, `||`, `!`
- **Побитовые**: `&`, `|`, `^`, `~`, `<<`, `>>`, `>>>`
- **Присваивания**: `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `|=`, `^=`, `<<=`, `>>=`, `>>>=`
- **Прочие**: `.`, `?`, `:`

### Разделители

`(`, `)`, `{`, `}`, `[`, `]`, `;`, `,`, `@`

### Комментарии

- **Однострочные**: `// comment`
- **Многострочные**: `/* comment */`

### Escape-последовательности

`\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\b`, `\f`, `\uXXXX`

## Обработка ошибок

Лексер обнаруживает и сообщает о следующих ошибках:

- Недопустимые символы
- Незакрытые строковые литералы
- Незакрытые символьные литералы
- Недопустимые escape-последовательности
- Незакрытые многострочные комментарии

Лексер продолжает анализ после обнаружения ошибки, чтобы найти все ошибки за один проход.

## Текущий статус

✅ Задача 1: Созданы базовые структуры данных
✅ Задача 2: Реализован CharacterStream
✅ Задача 4: Реализован базовый Lexer с ключевыми словами и идентификаторами
✅ Задача 6: Реализовано распознавание числовых литералов
✅ Задача 7: Реализовано распознавание строковых и символьных литералов
✅ Задача 8: Реализовано распознавание булевых и null литералов
✅ Задача 10: Реализовано распознавание операторов
✅ Задача 11: Реализовано распознавание разделителей
✅ Задача 12: Реализована обработка комментариев
✅ Задача 14: Реализована обработка ошибок
✅ Задача 15: Создан полнофункциональный CLI инструмент

## Лицензия

Этот проект создан в образовательных целях как часть курса по разработке компиляторов.
