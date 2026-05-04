#!/usr/bin/env python3
"""
Простой запуск тестов для обработки ошибок без pytest.
"""

import sys
from src.lexer import Lexer, ErrorHandler
from src.token import TokenType, Position


def test_error_handler_creation():
    """Проверка создания обработчика ошибок"""
    handler = ErrorHandler()
    assert not handler.has_errors()
    assert handler.get_errors() == []
    print("✓ test_error_handler_creation")


def test_report_single_error():
    """Проверка сообщения об одной ошибке"""
    handler = ErrorHandler()
    handler.report_error("Test error", Position(1, 5))
    
    assert handler.has_errors()
    errors = handler.get_errors()
    assert len(errors) == 1
    assert "Lexical error at 1:5: Test error" in errors[0]
    print("✓ test_report_single_error")


def test_invalid_character():
    """Проверка обработки недопустимого символа"""
    lexer = Lexer("int x = 5; # comment")
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 1
    assert "Invalid character '#'" in errors[0]
    assert "1:12" in errors[0]
    print("✓ test_invalid_character")


def test_unterminated_string():
    """Проверка незакрытого строкового литерала"""
    lexer = Lexer('String s = "Hello')
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 1
    assert "Unterminated string literal" in errors[0]
    print("✓ test_unterminated_string")


def test_unterminated_char():
    """Проверка незакрытого символьного литерала"""
    lexer = Lexer("char c = 'a")
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 1
    assert "Unterminated character literal" in errors[0]
    print("✓ test_unterminated_char")


def test_invalid_escape_in_string():
    """Проверка недопустимой escape-последовательности в строке"""
    lexer = Lexer(r'String s = "Hello\qWorld";')
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 1
    assert "Invalid escape sequence '\\q'" in errors[0]
    print("✓ test_invalid_escape_in_string")


def test_invalid_escape_in_char():
    """Проверка недопустимой escape-последовательности в символе"""
    lexer = Lexer(r"char c = '\k';")
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 1
    assert "Invalid escape sequence '\\k'" in errors[0]
    print("✓ test_invalid_escape_in_char")


def test_unterminated_comment():
    """Проверка незакрытого многострочного комментария"""
    lexer = Lexer("int x = 5; /* comment")
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 1
    assert "Unterminated multi-line comment" in errors[0]
    print("✓ test_unterminated_comment")


def test_multiple_errors():
    """Проверка сбора нескольких ошибок"""
    code = '''String s = "unclosed
char c = 'x;
int x = 5 # invalid
/* unclosed comment'''
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    
    assert lexer.has_errors()
    errors = lexer.get_errors()
    assert len(errors) == 4
    
    error_text = ' '.join(errors)
    assert "Unterminated string literal" in error_text
    assert "Unterminated character literal" in error_text
    assert "Invalid character" in error_text
    assert "Unterminated multi-line comment" in error_text
    print("✓ test_multiple_errors")


def test_continues_after_error():
    """Проверка продолжения анализа после ошибки"""
    lexer = Lexer("int x # = 5;")
    tokens = lexer.tokenize()
    
    # Должны найти все валидные токены
    token_types = [t.type for t in tokens]
    assert TokenType.KEYWORD in token_types  # int
    assert TokenType.IDENTIFIER in token_types  # x
    assert TokenType.OPERATOR in token_types  # =
    assert TokenType.INTEGER_LITERAL in token_types  # 5
    
    # И должна быть одна ошибка
    assert lexer.has_errors()
    assert len(lexer.get_errors()) == 1
    print("✓ test_continues_after_error")


def test_valid_tokens_after_errors():
    """Проверка распознавания валидных токенов после ошибок"""
    code = '''int valid = 42;
String bad = "unclosed
boolean ok = true;'''
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    
    # Должны найти все валидные токены
    lexemes = [t.lexeme for t in tokens if t.type != TokenType.EOF]
    assert 'int' in lexemes
    assert 'valid' in lexemes
    assert '42' in lexemes
    assert 'boolean' in lexemes
    assert 'ok' in lexemes
    assert 'true' in lexemes
    
    # И должна быть ошибка
    assert lexer.has_errors()
    print("✓ test_valid_tokens_after_errors")


def test_error_message_format():
    """Проверка формата сообщений об ошибках"""
    lexer = Lexer("int x = 5; # comment")
    tokens = lexer.tokenize()
    
    errors = lexer.get_errors()
    assert len(errors) == 1
    
    # Формат: "Lexical error at line:column: description"
    assert "Lexical error at" in errors[0]
    assert ":" in errors[0]
    assert "Invalid character" in errors[0]
    print("✓ test_error_message_format")


def test_no_errors_on_valid_code():
    """Проверка отсутствия ошибок на валидном коде"""
    lexer = Lexer("int x = 5; String s = \"Hello\";")
    tokens = lexer.tokenize()
    
    assert not lexer.has_errors()
    print("✓ test_no_errors_on_valid_code")


def main():
    """Запуск всех тестов"""
    print("Запуск тестов обработки ошибок...")
    print("=" * 60)
    
    tests = [
        test_error_handler_creation,
        test_report_single_error,
        test_invalid_character,
        test_unterminated_string,
        test_unterminated_char,
        test_invalid_escape_in_string,
        test_invalid_escape_in_char,
        test_unterminated_comment,
        test_multiple_errors,
        test_continues_after_error,
        test_valid_tokens_after_errors,
        test_error_message_format,
        test_no_errors_on_valid_code,
    ]
    
    failed = 0
    for test in tests:
        try:
            test()
        except AssertionError as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: Unexpected error: {e}")
            failed += 1
    
    print("=" * 60)
    print(f"Пройдено: {len(tests) - failed}/{len(tests)}")
    
    if failed > 0:
        print(f"Провалено: {failed}")
        sys.exit(1)
    else:
        print("Все тесты пройдены успешно!")
        sys.exit(0)


if __name__ == "__main__":
    main()
