# 🚀 НАЧНИТЕ ЗДЕСЬ!

## Лексический анализатор Java - Быстрый старт

**Статус:** ✅ Готов к использованию | **Тесты:** 47/47 пройдено

---

## ⚡ За 60 секунд

### 1. Запустите тесты (30 сек)

```bash
python3 tests/test_token.py
python3 run_character_stream_tests.py
python3 run_error_tests.py
```

✅ Ожидается: **47/47 тестов пройдено**

### 2. Попробуйте CLI (15 сек)

```bash
python3 java_tokenize.py "int x = 42;"
```

✅ Ожидается: Список токенов

### 3. Запустите демо (15 сек)

```bash
python3 demo_lexer.py
```

✅ Ожидается: 10 примеров работы

---

## 📚 Куда дальше?

### Новичок?
👉 **[INDEX.md](INDEX.md)** - Навигация по всем документам  
👉 **[GETTING_STARTED.md](GETTING_STARTED.md)** - Пошаговое руководство

### Опытный разработчик?
👉 **[QUICKSTART.md](QUICKSTART.md)** - Быстрый старт  
👉 **[README.md](README.md)** - Полная документация

### Нужны результаты?
👉 **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Итоговая сводка  
👉 **[TEST_REPORT.md](TEST_REPORT.md)** - Отчет о тестировании

---

## 🎯 Основные команды

```bash
# Токенизация строки
python3 java_tokenize.py "int x = 42;"

# Токенизация файла
python3 java_tokenize.py -f test_all_literals.java

# JSON формат
python3 java_tokenize.py --format json "int x = 5;"

# Подробный вывод
python3 java_tokenize.py --verbose "int x = 42;"

# Только ошибки
python3 java_tokenize.py --errors-only "String s = \"unclosed;"
```

---

## ✨ Что умеет?

✅ Все 50 ключевых слов Java  
✅ Числовые литералы (decimal, hex, binary, octal)  
✅ Строки и символы с escape-последовательностями  
✅ Все операторы и разделители  
✅ Комментарии (// и /* */)  
✅ Обработка ошибок с позициями  
✅ CLI с JSON выводом

---

## 📖 Документация

| Документ | Для кого | Время чтения |
|----------|----------|--------------|
| [INDEX.md](INDEX.md) | Все | 2 мин |
| [GETTING_STARTED.md](GETTING_STARTED.md) | Новички | 10 мин |
| [QUICKSTART.md](QUICKSTART.md) | Опытные | 5 мин |
| [README.md](README.md) | Разработчики | 15 мин |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Менеджеры | 3 мин |

---

## 🎓 Использование как библиотеки

```python
from src.lexer import Lexer

# Создать лексер
lexer = Lexer("int x = 5;")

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

---

## 🆘 Проблемы?

1. **Python не найден?**
   ```bash
   python3 --version  # Должна быть 3.6+
   ```

2. **Тесты не проходят?**
   ```bash
   # Проверьте, что находитесь в корневой директории
   ls src/ tests/
   ```

3. **Нужна помощь?**
   - См. [GETTING_STARTED.md](GETTING_STARTED.md)
   - Запустите demo_*.py для примеров

---

## 🎉 Готово!

**Система полностью готова к работе!**

**Следующий шаг:** Откройте [INDEX.md](INDEX.md) для навигации

---

**Версия:** 1.0 | **Статус:** ✅ Production Ready | **Тесты:** 47/47 ✅
