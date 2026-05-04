"""
Простой запуск тестов CharacterStream без pytest
"""

import sys
sys.path.insert(0, '.')

from src.character_stream import CharacterStream
from src.token import Position


def run_test(test_name, test_func):
    """Запуск одного теста"""
    try:
        test_func()
        print(f"✓ {test_name}")
        return True
    except AssertionError as e:
        print(f"✗ {test_name}: {e}")
        return False
    except Exception as e:
        print(f"✗ {test_name}: Ошибка - {e}")
        return False


# Тесты базовой функциональности
def test_empty_source():
    stream = CharacterStream("")
    assert stream.is_at_end()
    assert stream.peek() is None
    assert stream.advance() is None


def test_single_character():
    stream = CharacterStream("A")
    assert not stream.is_at_end()
    assert stream.peek() == "A"
    assert stream.advance() == "A"
    assert stream.is_at_end()


def test_multiple_characters():
    stream = CharacterStream("ABC")
    assert stream.advance() == "A"
    assert stream.advance() == "B"
    assert stream.advance() == "C"
    assert stream.is_at_end()


# Тесты peek
def test_peek_without_advance():
    stream = CharacterStream("ABC")
    assert stream.peek() == "A"
    assert stream.peek() == "A"
    assert stream.peek(0) == "A"


def test_peek_with_offset():
    stream = CharacterStream("ABCDE")
    assert stream.peek(0) == "A"
    assert stream.peek(1) == "B"
    assert stream.peek(2) == "C"
    assert stream.peek(3) == "D"
    assert stream.peek(4) == "E"
    assert stream.peek(5) is None


def test_peek_after_advance():
    stream = CharacterStream("ABC")
    stream.advance()
    assert stream.peek() == "B"
    assert stream.peek(1) == "C"
    assert stream.peek(2) is None


# Тесты позиций
def test_initial_position():
    stream = CharacterStream("test")
    pos = stream.get_position()
    assert pos.line == 1
    assert pos.column == 1


def test_position_advance_single_line():
    stream = CharacterStream("ABC")
    
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 1
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 2
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 3
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 4


def test_position_with_newline():
    stream = CharacterStream("AB\nCD")
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 2
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 3
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 2 and pos.column == 1
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 2 and pos.column == 2
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 2 and pos.column == 3


def test_position_multiple_newlines():
    stream = CharacterStream("A\n\nB")
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 1 and pos.column == 2
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 2 and pos.column == 1
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 3 and pos.column == 1
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 3 and pos.column == 2


# Тесты конца потока
def test_is_at_end_empty():
    stream = CharacterStream("")
    assert stream.is_at_end()


def test_is_at_end_before_reading():
    stream = CharacterStream("A")
    assert not stream.is_at_end()


def test_is_at_end_after_reading_all():
    stream = CharacterStream("AB")
    stream.advance()
    stream.advance()
    assert stream.is_at_end()


def test_advance_at_end():
    stream = CharacterStream("A")
    stream.advance()
    assert stream.advance() is None
    assert stream.advance() is None


def test_peek_at_end():
    stream = CharacterStream("A")
    stream.advance()
    assert stream.peek() is None
    assert stream.peek(0) is None
    assert stream.peek(1) is None


# Реальные сценарии
def test_java_code_snippet():
    source = "int x = 5;"
    stream = CharacterStream(source)
    
    chars = []
    while not stream.is_at_end():
        chars.append(stream.advance())
    
    assert "".join(chars) == source


def test_multiline_java_code():
    source = "int x = 5;\nint y = 10;"
    stream = CharacterStream(source)
    
    line1_chars = []
    while stream.peek() != '\n' and not stream.is_at_end():
        line1_chars.append(stream.advance())
    
    assert "".join(line1_chars) == "int x = 5;"
    
    stream.advance()
    pos = stream.get_position()
    assert pos.line == 2 and pos.column == 1


def test_whitespace_handling():
    source = "  \t\n  "
    stream = CharacterStream(source)
    
    assert stream.advance() == " "
    assert stream.advance() == " "
    assert stream.advance() == "\t"
    assert stream.advance() == "\n"
    
    pos = stream.get_position()
    assert pos.line == 2 and pos.column == 1
    
    assert stream.advance() == " "
    assert stream.advance() == " "
    assert stream.is_at_end()


if __name__ == "__main__":
    print("Запуск тестов для CharacterStream...\n")
    
    tests = [
        ("test_empty_source", test_empty_source),
        ("test_single_character", test_single_character),
        ("test_multiple_characters", test_multiple_characters),
        ("test_peek_without_advance", test_peek_without_advance),
        ("test_peek_with_offset", test_peek_with_offset),
        ("test_peek_after_advance", test_peek_after_advance),
        ("test_initial_position", test_initial_position),
        ("test_position_advance_single_line", test_position_advance_single_line),
        ("test_position_with_newline", test_position_with_newline),
        ("test_position_multiple_newlines", test_position_multiple_newlines),
        ("test_is_at_end_empty", test_is_at_end_empty),
        ("test_is_at_end_before_reading", test_is_at_end_before_reading),
        ("test_is_at_end_after_reading_all", test_is_at_end_after_reading_all),
        ("test_advance_at_end", test_advance_at_end),
        ("test_peek_at_end", test_peek_at_end),
        ("test_java_code_snippet", test_java_code_snippet),
        ("test_multiline_java_code", test_multiline_java_code),
        ("test_whitespace_handling", test_whitespace_handling),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        if run_test(test_name, test_func):
            passed += 1
        else:
            failed += 1
    
    print(f"\nРезультаты: {passed} пройдено, {failed} провалено")
    
    if failed == 0:
        print("Все тесты пройдены успешно! ✓")
