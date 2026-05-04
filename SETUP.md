# Руководство по установке

## Требования

- Python 3.7 или выше
- pip (менеджер пакетов Python)

## Установка зависимостей

### Вариант 1: Использование pip (рекомендуется)

```bash
pip install -r requirements.txt
```

или

```bash
pip3 install -r requirements.txt
```

### Вариант 2: Установка вручную

```bash
pip install pytest>=7.4.0
pip install hypothesis>=6.82.0
```

### Вариант 3: Если pip не установлен

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt
```

#### Fedora/RHEL:
```bash
sudo dnf install python3-pip
pip3 install -r requirements.txt
```

#### macOS:
```bash
# Установите Homebrew, если еще не установлен
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Установите Python (включает pip)
brew install python

# Установите зависимости
pip3 install -r requirements.txt
```

## Проверка установки

### Проверка Python:
```bash
python3 --version
```

### Проверка pytest:
```bash
python3 -m pytest --version
```

### Проверка hypothesis:
```bash
python3 -c "import hypothesis; print(hypothesis.__version__)"
```

## Запуск проекта

### Демонстрационный скрипт:
```bash
python3 demo_tokens.py
```

### Запуск тестов:

#### С pytest (если установлен):
```bash
python3 -m pytest
```

или

```bash
pytest
```

#### Без pytest (встроенный запуск):
```bash
python3 tests/test_token.py
```

## Устранение проблем

### Проблема: "Command 'python' not found"
**Решение:** Используйте `python3` вместо `python`

### Проблема: "No module named pip"
**Решение:** Установите pip для вашей системы (см. Вариант 3 выше)

### Проблема: "Permission denied"
**Решение:** Используйте `--user` флаг:
```bash
pip3 install --user -r requirements.txt
```

### Проблема: Старая версия Python
**Решение:** Обновите Python до версии 3.7 или выше
