"""
Модульные тесты для базовых структур данных токенов.
"""

import sys
import os

# Добавляем родительскую директорию в путь для импорта
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.token import Token, TokenType, Position


def test_position_creation():
    """Проверка создания позиции"""
    pos = Position(line=5, column=10)
    assert pos.line == 5
    assert pos.column == 10


def test_position_string_representation():
    """Проверка строкового представления позиции"""
    pos = Position(line=3, column=7)
    assert str(pos) == "3:7"


def test_token_creation_keyword():
    """Проверка создания токена ключевого слова"""
    token = Token(
        type=TokenType.KEYWORD,
        lexeme="class",
        value="class",
        position=Position(1, 1)
    )
    assert token.type == TokenType.KEYWORD
    assert token.lexeme == "class"
    assert token.value == "class"
    assert token.position.line == 1
    assert token.position.column == 1


def test_token_creation_identifier():
    """Проверка создания токена идентификатора"""
    token = Token(
        type=TokenType.IDENTIFIER,
        lexeme="myVar",
        value="myVar",
        position=Position(2, 5)
    )
    assert token.type == TokenType.IDENTIFIER
    assert token.lexeme == "myVar"
    assert token.value == "myVar"


def test_token_creation_integer_literal():
    """Проверка создания токена целочисленного литерала"""
    token = Token(
        type=TokenType.INTEGER_LITERAL,
        lexeme="42",
        value=42,
        position=Position(3, 10)
    )
    assert token.type == TokenType.INTEGER_LITERAL
    assert token.lexeme == "42"
    assert token.value == 42


def test_token_creation_float_literal():
    """Проверка создания токена литерала с плавающей точкой"""
    token = Token(
        type=TokenType.FLOATING_POINT_LITERAL,
        lexeme="3.14",
        value=3.14,
        position=Position(4, 1)
    )
    assert token.type == TokenType.FLOATING_POINT_LITERAL
    assert token.lexeme == "3.14"
    assert token.value == 3.14


def test_token_creation_string_literal():
    """Проверка создания токена строкового литерала"""
    token = Token(
        type=TokenType.STRING_LITERAL,
        lexeme='"Hello"',
        value="Hello",
        position=Position(5, 1)
    )
    assert token.type == TokenType.STRING_LITERAL
    assert token.lexeme == '"Hello"'
    assert token.value == "Hello"


def test_token_creation_char_literal():
    """Проверка создания токена символьного литерала"""
    token = Token(
        type=TokenType.CHAR_LITERAL,
        lexeme="'A'",
        value='A',
        position=Position(6, 1)
    )
    assert token.type == TokenType.CHAR_LITERAL
    assert token.lexeme == "'A'"
    assert token.value == 'A'


def test_token_creation_boolean_literal():
    """Проверка создания токена булева литерала"""
    token = Token(
        type=TokenType.BOOLEAN_LITERAL,
        lexeme="true",
        value=True,
        position=Position(7, 1)
    )
    assert token.type == TokenType.BOOLEAN_LITERAL
    assert token.value is True


def test_token_creation_null_literal():
    """Проверка создания токена null литерала"""
    token = Token(
        type=TokenType.NULL_LITERAL,
        lexeme="null",
        value=None,
        position=Position(8, 1)
    )
    assert token.type == TokenType.NULL_LITERAL
    assert token.value is None


def test_token_creation_operator():
    """Проверка создания токена оператора"""
    token = Token(
        type=TokenType.OPERATOR,
        lexeme="==",
        value="==",
        position=Position(9, 5)
    )
    assert token.type == TokenType.OPERATOR
    assert token.lexeme == "=="


def test_token_creation_delimiter():
    """Проверка создания токена разделителя"""
    token = Token(
        type=TokenType.DELIMITER,
        lexeme=";",
        value=";",
        position=Position(10, 1)
    )
    assert token.type == TokenType.DELIMITER
    assert token.lexeme == ";"


def test_token_creation_eof():
    """Проверка создания токена EOF"""
    token = Token(
        type=TokenType.EOF,
        lexeme="",
        value=None,
        position=Position(11, 1)
    )
    assert token.type == TokenType.EOF
    assert token.lexeme == ""


def test_token_string_representation_with_value():
    """Проверка строкового представления токена с интерпретированным значением"""
    token = Token(
        type=TokenType.INTEGER_LITERAL,
        lexeme="42",
        value=42,
        position=Position(1, 1)
    )
    result = str(token)
    assert "INTEGER_LITERAL" in result
    assert "'42'" in result
    assert "42" in result
    assert "1:1" in result


def test_token_string_representation_without_value():
    """Проверка строкового представления токена без интерпретированного значения"""
    token = Token(
        type=TokenType.KEYWORD,
        lexeme="class",
        value="class",
        position=Position(1, 1)
    )
    result = str(token)
    assert "KEYWORD" in result
    assert "'class'" in result
    assert "1:1" in result


def test_all_token_types_exist():
    """Проверка наличия всех типов токенов"""
    expected_types = [
        'KEYWORD', 'IDENTIFIER', 'INTEGER_LITERAL', 'FLOATING_POINT_LITERAL',
        'STRING_LITERAL', 'CHAR_LITERAL', 'BOOLEAN_LITERAL', 'NULL_LITERAL',
        'OPERATOR', 'DELIMITER', 'EOF', 'ERROR'
    ]
    
    for type_name in expected_types:
        assert hasattr(TokenType, type_name), f"TokenType.{type_name} не существует"


if __name__ == "__main__":
    # Запуск тестов без pytest для демонстрации
    print("Запуск тестов для структур данных токенов...\n")
    
    test_functions = [
        test_position_creation,
        test_position_string_representation,
        test_token_creation_keyword,
        test_token_creation_identifier,
        test_token_creation_integer_literal,
        test_token_creation_float_literal,
        test_token_creation_string_literal,
        test_token_creation_char_literal,
        test_token_creation_boolean_literal,
        test_token_creation_null_literal,
        test_token_creation_operator,
        test_token_creation_delimiter,
        test_token_creation_eof,
        test_token_string_representation_with_value,
        test_token_string_representation_without_value,
        test_all_token_types_exist
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            print(f"✓ {test_func.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_func.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__}: Ошибка - {e}")
            failed += 1
    
    print(f"\nРезультаты: {passed} пройдено, {failed} провалено")
    
    if failed == 0:
        print("Все тесты пройдены успешно! ✓")
