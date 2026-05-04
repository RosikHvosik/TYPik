# Начало работы с лексическим анализатором Java

## 📋 Содержание

1. [Быстрая проверка](#быстрая-проверка)
2. [Запуск тестов](#запуск-тестов)
3. [Использование CLI](#использование-cli)
4. [Демонстрационные примеры](#демонстрационные-примеры)
5. [Структура проекта](#структура-проекта)
6. [Документация](#документация)

## 🚀 Быстрая проверка

Выполните эти команды для проверки работоспособности системы:

```bash
# 1. Запустить все тесты (47 тестов)
python3 tests/test_token.py
python3 run_character_stream_tests.py
python3 run_error_tests.py

# 2. Протестировать CLI
python3 java_tokenize.py "int x = 42;"

# 3. Запустить демо
python3 demo_lexer.py
```

Если все команды выполнились успешно - система работает! ✅

## 🧪 Запуск тестов

### Модульные тесты (без pytest)

```bash
# Тесты Token (16 тестов)
python3 tests/test_token.py

# Тесты CharacterStream (18 тестов)
python3 run_character_stream_tests.py

# Тесты обработки ошибок (13 тестов)
python3 run_error_tests.py
```

**Ожидаемый результат:** Все 47 тестов должны пройти ✅

### С pytest (опционально)

Если установлен pytest:

```bash
# Установить pytest
pip3 install -r requirements.txt

# Запустить все тесты
pytest

# С подробным выводом
pytest -v
```

## 💻 Использование CLI

### Основные команды

```bash
# Токенизация строки
python3 java_tokenize.py "int x = 42;"

# Токенизация файла
python3 java_tokenize.py -f test_all_literals.java

# Подробный вывод с позициями
python3 java_tokenize.py --verbose "int x = 42;"

# JSON формат
python3 java_tokenize.py --format json "int x = 5;"

# Только ошибки
python3 java_tokenize.py --errors-only "String s = \"unclosed;"

# Из stdin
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

# Булевы и null
python3 java_tokenize.py -f test_boolean_null.java

# Комплексный код
python3 java_tokenize.py -f test_comprehensive.java --verbose

# Обработка ошибок
python3 java_tokenize.py -f test_error_handling.java --errors-only
```

### Опции CLI

```
-f, --file FILE          Файл с исходным кодом Java
--format {text,json}     Формат вывода (по умолчанию: text)
--errors-only            Выводить только ошибки
-v, --verbose            Подробный вывод с позициями
-h, --help               Показать справку
```

## 🎯 Демонстрационные примеры

Запустите демонстрационные скрипты для изучения возможностей:

```bash
# 1. Базовые токены
python3 demo_tokens.py

# 2. CharacterStream
python3 demo_character_stream.py

# 3. Лексер с ключевыми словами
python3 demo_lexer.py

# 4. Числовые литералы
python3 demo_numbers.py

# 5. Строковые литералы
python3 demo_strings.py

# 6. Булевы и null
python3 demo_boolean_null.py

# 7. Операторы
python3 demo_operators.py

# 8. Разделители
python3 demo_delimiters.py

# 9. Обработка ошибок
python3 demo_error_handling.py
```

Каждый скрипт демонстрирует конкретную функциональность с примерами.

## 📁 Структура проекта

```
.
├── src/                          # Исходный код
│   ├── token.py                 # Token, TokenType, Position
│   ├── character_stream.py      # CharacterStream
│   └── lexer.py                 # Lexer, ErrorHandler
│
├── tests/                        # Модульные тесты
│   ├── test_token.py            # Тесты Token
│   ├── test_character_stream.py # Тесты CharacterStream
│   ├── test_delimiters.py       # Тесты разделителей
│   └── test_error_handling.py   # Тесты обработки ошибок
│
├── demo_*.py                     # Демонстрационные скрипты
├── test_*.java                   # Тестовые Java файлы
├── run_*_tests.py               # Запуск тестов без pytest
│
├── java_tokenize.py             # CLI инструмент
├── requirements.txt             # Зависимости Python
├── pytest.ini                   # Конфигурация pytest
│
└── Документация:
    ├── README.md                # Полная документация
    ├── QUICKSTART.md            # Быстрый старт
    ├── GETTING_STARTED.md       # Этот файл
    ├── TEST_REPORT.md           # Отчет о тестировании
    ├── SETUP.md                 # Детальная установка
    ├── FINAL_PROJECT_REPORT.md  # Итоговый отчет
    └── CHECKPOINT5_FINAL_VALIDATION.md  # Финальная проверка
```

## 📚 Документация

### Основные документы

1. **GETTING_STARTED.md** (этот файл) - начало работы
2. **QUICKSTART.md** - быстрый старт и основные команды
3. **README.md** - полная документация проекта
4. **TEST_REPORT.md** - детальный отчет о тестировании

### Дополнительные документы

- **SETUP.md** - детальные инструкции по установке
- **FINAL_PROJECT_REPORT.md** - итоговый отчет проекта
- **CHECKPOINT5_FINAL_VALIDATION.md** - результаты финальной проверки

## 🎓 Использование как библиотеки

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

### Фильтрация токенов

```python
from src.lexer import Lexer
from src.token import TokenType

source = "public class MyClass { }"
lexer = Lexer(source)
tokens = lexer.tokenize()

# Получить только ключевые слова
keywords = [t for t in tokens if t.type == TokenType.KEYWORD]

# Получить только идентификаторы
identifiers = [t for t in tokens if t.type == TokenType.IDENTIFIER]

# Вывести с позициями
for token in tokens:
    print(f"{token.type.name}: {token.lexeme} at {token.position}")
```

## ✨ Возможности

✅ **Все 50 ключевых слов Java**
✅ **Идентификаторы**
✅ **Числовые литералы** (decimal, hex, binary, octal)
✅ **Строковые и символьные литералы** с escape-последовательностями
✅ **Булевы литералы** (true, false) и null
✅ **Все операторы Java**
✅ **Разделители**
✅ **Комментарии** (// и /* */)
✅ **Обработка ошибок** с позициями
✅ **CLI** с JSON и текстовым выводом

## 🔍 Проверка результатов

### Ожидаемые результаты тестов

```bash
# tests/test_token.py
Результаты: 16 пройдено, 0 провалено ✅

# run_character_stream_tests.py
Результаты: 18 пройдено, 0 провалено ✅

# run_error_tests.py
Пройдено: 13/13 ✅
```

### Пример вывода CLI

```bash
$ python3 java_tokenize.py "int x = 42;"

KEYWORD('int')
IDENTIFIER('x')
OPERATOR('=')
INTEGER_LITERAL('42', 42)
DELIMITER(';')
EOF('')
```

## 🆘 Помощь

### Проблемы с запуском

1. **Python не найден:**
   ```bash
   # Проверьте версию Python
   python3 --version
   
   # Должна быть 3.6 или выше
   ```

2. **Модуль не найден:**
   ```bash
   # Убедитесь, что находитесь в корневой директории проекта
   pwd
   
   # Должны видеть папки src/ и tests/
   ls
   ```

3. **Тесты не проходят:**
   ```bash
   # Проверьте целостность файлов
   python3 -c "from src.lexer import Lexer; print('OK')"
   ```

### Дополнительная информация

- Все тесты должны проходить без ошибок
- CLI должен работать с любым валидным Java кодом
- Демонстрационные скрипты показывают примеры использования

## 🎉 Готово!

Теперь вы готовы использовать лексический анализатор Java:

1. ✅ Тесты пройдены
2. ✅ CLI работает
3. ✅ Демо запускаются
4. ✅ Документация изучена

**Следующие шаги:**
- Изучите примеры в demo_*.py
- Попробуйте токенизировать свой Java код
- Прочитайте полную документацию в README.md

---

**Вопросы?** См. README.md для полной документации
