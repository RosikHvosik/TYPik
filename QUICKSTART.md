# Быстрый старт - Лексический анализатор Java

## Установка

1. Убедитесь, что установлен Python 3.6+:
```bash
python3 --version
```

2. Установите зависимости (опционально, для pytest):
```bash
pip3 install -r requirements.txt
```

## Запуск тестов

### Все тесты (без pytest)

```bash
# Тесты структур данных Token
python3 tests/test_token.py

# Тесты CharacterStream
python3 run_character_stream_tests.py

# Тесты обработки ошибок
python3 run_error_tests.py
```

### С pytest (если установлен)

```bash
# Все тесты
pytest

# С подробным выводом
pytest -v

# Конкретный тест
pytest tests/test_error_handling.py -v
```

## Использование CLI

### Базовые примеры

```bash
# Токенизация строки кода
python3 java_tokenize.py "int x = 42;"

# Токенизация файла
python3 java_tokenize.py -f test_all_literals.java

# Подробный вывод с позициями
python3 java_tokenize.py --verbose "int x = 42;"

# JSON формат
python3 java_tokenize.py --format json "int x = 5;"

# Только ошибки
python3 java_tokenize.py --errors-only "String s = \"unclosed;"

# Чтение из stdin
echo "int x = 5;" | python3 java_tokenize.py
```

### Примеры с тестовыми файлами

```bash
# Все типы литералов
python3 java_tokenize.py -f test_all_literals.java

# Операторы
python3 java_tokenize.py -f test_operators.java

# Строковые литералы
python3 java_tokenize.py -f test_strings.java

# Комплексный код
python3 java_tokenize.py -f test_comprehensive.java --verbose
```

## Демонстрационные скрипты

```bash
# Базовые токены
python3 demo_tokens.py

# CharacterStream
python3 demo_character_stream.py

# Лексер с ключевыми словами
python3 demo_lexer.py

# Числовые литералы
python3 demo_numbers.py

# Строковые литералы
python3 demo_strings.py

# Булевы и null
python3 demo_boolean_null.py

# Операторы
python3 demo_operators.py

# Разделители
python3 demo_delimiters.py

# Обработка ошибок
python3 demo_error_handling.py
```

## Использование как библиотеки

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

## Структура проекта

```
.
├── src/                    # Исходный код
│   ├── token.py           # Token, TokenType, Position
│   ├── character_stream.py # CharacterStream
│   └── lexer.py           # Lexer, ErrorHandler
├── tests/                  # Модульные тесты
│   ├── test_token.py
│   ├── test_character_stream.py
│   ├── test_delimiters.py
│   └── test_error_handling.py
├── demo_*.py              # Демонстрационные скрипты
├── test_*.java            # Тестовые Java файлы
├── java_tokenize.py       # CLI инструмент
├── run_*_tests.py         # Запуск тестов без pytest
└── README.md              # Полная документация
```

## Проверка работоспособности

Выполните эти команды для быстрой проверки:

```bash
# 1. Тесты Token (16 тестов)
python3 tests/test_token.py

# 2. Тесты CharacterStream (18 тестов)
python3 run_character_stream_tests.py

# 3. Тесты обработки ошибок (13 тестов)
python3 run_error_tests.py

# 4. CLI базовый тест
python3 java_tokenize.py "int x = 42;"

# 5. CLI с файлом
python3 java_tokenize.py -f test_all_literals.java
```

Если все команды выполнились успешно - система работает корректно!

## Возможности

✅ Все 50 ключевых слов Java
✅ Идентификаторы
✅ Числовые литералы (десятичные, hex, binary, octal)
✅ Строковые и символьные литералы с escape-последовательностями
✅ Булевы литералы (true, false) и null
✅ Все операторы Java
✅ Разделители
✅ Комментарии (// и /* */)
✅ Обработка ошибок с позициями
✅ CLI с JSON и текстовым выводом

## Дополнительная информация

- **README.md** - полная документация
- **FINAL_PROJECT_REPORT.md** - итоговый отчет проекта
- **CHECKPOINT5_FINAL_VALIDATION.md** - результаты финальной проверки
- **SETUP.md** - детальные инструкции по установке
