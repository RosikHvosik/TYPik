# Лексический анализатор Java - Навигация по документации

## 🎯 Быстрый доступ

### Для начинающих
- 📖 **[GETTING_STARTED.md](GETTING_STARTED.md)** - Начните здесь! Пошаговое руководство
- ⚡ **[QUICKSTART.md](QUICKSTART.md)** - Быстрый старт за 5 минут

### Для разработчиков
- 📘 **[README.md](README.md)** - Полная документация проекта
- 🧪 **[TEST_REPORT.md](TEST_REPORT.md)** - Детальный отчет о тестировании (47 тестов)
- 🔧 **[SETUP.md](SETUP.md)** - Детальные инструкции по установке

### Отчеты и результаты
- 📊 **[FINAL_PROJECT_REPORT.md](FINAL_PROJECT_REPORT.md)** - Итоговый отчет проекта
- ✅ **[CHECKPOINT5_FINAL_VALIDATION.md](CHECKPOINT5_FINAL_VALIDATION.md)** - Финальная проверка

## 📋 Структура документации

### 1. Начало работы

| Документ | Описание | Для кого |
|----------|----------|----------|
| [GETTING_STARTED.md](GETTING_STARTED.md) | Пошаговое руководство | Новички |
| [QUICKSTART.md](QUICKSTART.md) | Быстрый старт | Опытные |
| [SETUP.md](SETUP.md) | Детальная установка | Все |

### 2. Основная документация

| Документ | Описание | Содержание |
|----------|----------|------------|
| [README.md](README.md) | Полная документация | API, примеры, возможности |
| [TEST_REPORT.md](TEST_REPORT.md) | Отчет о тестировании | 47 тестов, результаты |

### 3. Отчеты проекта

| Документ | Описание | Статус |
|----------|----------|--------|
| [FINAL_PROJECT_REPORT.md](FINAL_PROJECT_REPORT.md) | Итоговый отчет | ✅ Завершен |
| [CHECKPOINT5_FINAL_VALIDATION.md](CHECKPOINT5_FINAL_VALIDATION.md) | Финальная проверка | ✅ Пройдена |

## 🚀 Быстрые команды

### Тестирование
```bash
# Все тесты (47 тестов)
python3 tests/test_token.py
python3 run_character_stream_tests.py
python3 run_error_tests.py
```

### CLI
```bash
# Базовое использование
python3 java_tokenize.py "int x = 42;"

# С файлом
python3 java_tokenize.py -f test_all_literals.java

# JSON формат
python3 java_tokenize.py --format json "int x = 5;"
```

### Демонстрация
```bash
# Запустить все демо
python3 demo_lexer.py
python3 demo_numbers.py
python3 demo_error_handling.py
```

## 📁 Файлы проекта

### Исходный код
```
src/
├── token.py              # Token, TokenType, Position
├── character_stream.py   # CharacterStream
└── lexer.py             # Lexer, ErrorHandler
```

### Тесты
```
tests/
├── test_token.py            # 16 тестов
├── test_character_stream.py # 18 тестов (требует pytest)
├── test_delimiters.py       # Тесты разделителей
└── test_error_handling.py   # 13 тестов (требует pytest)

run_character_stream_tests.py  # Запуск без pytest
run_error_tests.py             # Запуск без pytest
```

### Демонстрационные скрипты
```
demo_tokens.py              # Базовые токены
demo_character_stream.py    # CharacterStream
demo_lexer.py              # Лексер
demo_numbers.py            # Числовые литералы
demo_strings.py            # Строковые литералы
demo_boolean_null.py       # Булевы и null
demo_operators.py          # Операторы
demo_delimiters.py         # Разделители
demo_error_handling.py     # Обработка ошибок
```

### Тестовые Java файлы
```
test_all_literals.java     # Все типы литералов
test_operators.java        # Все операторы
test_strings.java          # Строковые литералы
test_boolean_null.java     # Булевы и null
test_comprehensive.java    # Комплексный код
test_error_handling.java   # Код с ошибками
```

### CLI инструмент
```
java_tokenize.py          # Основной CLI инструмент
```

## 🎓 Сценарии использования

### Сценарий 1: Первый запуск
1. Откройте [GETTING_STARTED.md](GETTING_STARTED.md)
2. Выполните быструю проверку
3. Запустите тесты
4. Попробуйте CLI

### Сценарий 2: Изучение возможностей
1. Прочитайте [README.md](README.md)
2. Запустите демонстрационные скрипты
3. Изучите примеры использования
4. Попробуйте свой код

### Сценарий 3: Интеграция в проект
1. Изучите API в [README.md](README.md)
2. Посмотрите примеры в demo_*.py
3. Используйте как библиотеку
4. Запустите тесты

### Сценарий 4: Проверка качества
1. Откройте [TEST_REPORT.md](TEST_REPORT.md)
2. Изучите результаты тестирования
3. Проверьте покрытие требований
4. Запустите тесты самостоятельно

## ✨ Возможности

- ✅ Все 50 ключевых слов Java
- ✅ Идентификаторы
- ✅ Числовые литералы (decimal, hex, binary, octal)
- ✅ Строковые и символьные литералы с escape
- ✅ Булевы (true, false) и null
- ✅ Все операторы Java
- ✅ Разделители
- ✅ Комментарии (// и /* */)
- ✅ Обработка ошибок с позициями
- ✅ CLI с JSON и текстовым выводом

## 📊 Статистика проекта

| Метрика | Значение |
|---------|----------|
| Строк кода | ~1200 |
| Тестов | 47 |
| Демо скриптов | 9 |
| Тестовых файлов | 6 |
| Документов | 7 |
| Покрытие требований | 100% |

## 🎯 Статус проекта

✅ **Проект завершен и протестирован**
- Все 47 тестов проходят
- CLI полностью функционален
- Все требования выполнены
- Документация полная

## 🔗 Быстрые ссылки

### Документация
- [Начало работы](GETTING_STARTED.md)
- [Быстрый старт](QUICKSTART.md)
- [Полная документация](README.md)
- [Отчет о тестировании](TEST_REPORT.md)

### Код
- [Исходный код](src/)
- [Тесты](tests/)
- [Демо](demo_lexer.py)
- [CLI](java_tokenize.py)

### Отчеты
- [Итоговый отчет](FINAL_PROJECT_REPORT.md)
- [Финальная проверка](CHECKPOINT5_FINAL_VALIDATION.md)

---

**Рекомендуемый порядок чтения:**
1. INDEX.md (этот файл) - обзор
2. GETTING_STARTED.md - начало работы
3. README.md - полная документация
4. TEST_REPORT.md - результаты тестирования

**Для быстрого старта:** [QUICKSTART.md](QUICKSTART.md)
