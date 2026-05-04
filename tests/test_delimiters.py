"""
Тесты для распознавания разделителей (Requirement 8)
"""

from src.lexer import Lexer
from src.token import TokenType


def test_all_delimiters():
    """Тест распознавания всех разделителей Java"""
    source = "( ) { } [ ] ; , @"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    # Убираем EOF токен
    delimiter_tokens = [t for t in tokens if t.type == TokenType.DELIMITER]
    
    # Проверяем, что все 9 разделителей распознаны
    assert len(delimiter_tokens) == 9
    
    # Проверяем каждый разделитель
    expected_delimiters = ['(', ')', '{', '}', '[', ']', ';', ',', '@']
    actual_delimiters = [t.lexeme for t in delimiter_tokens]
    
    assert actual_delimiters == expected_delimiters


def test_parentheses():
    """Тест круглых скобок"""
    source = "(a + b)"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 2
    assert delimiters[0].lexeme == '('
    assert delimiters[1].lexeme == ')'


def test_braces():
    """Тест фигурных скобок"""
    source = "{ int x = 5; }"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 3  # {, ;, }
    assert delimiters[0].lexeme == '{'
    assert delimiters[1].lexeme == ';'
    assert delimiters[2].lexeme == '}'


def test_brackets():
    """Тест квадратных скобок"""
    source = "int[] array"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 2
    assert delimiters[0].lexeme == '['
    assert delimiters[1].lexeme == ']'


def test_semicolon():
    """Тест точки с запятой"""
    source = "int x; int y;"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 2
    assert all(d.lexeme == ';' for d in delimiters)


def test_comma():
    """Тест запятой"""
    source = "int a, b, c"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 2
    assert all(d.lexeme == ',' for d in delimiters)


def test_at_symbol():
    """Тест символа @ (аннотации)"""
    source = "@Override"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 1
    assert delimiters[0].lexeme == '@'


def test_nested_delimiters():
    """Тест вложенных разделителей"""
    source = "array[i][j]"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    assert len(delimiters) == 4
    assert delimiters[0].lexeme == '['
    assert delimiters[1].lexeme == ']'
    assert delimiters[2].lexeme == '['
    assert delimiters[3].lexeme == ']'


def test_method_declaration_delimiters():
    """Тест разделителей в объявлении метода"""
    source = "public void method(int x, int y) { }"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    
    # Ожидаем: (, ,, ), {, }
    assert len(delimiters) == 5
    assert delimiters[0].lexeme == '('
    assert delimiters[1].lexeme == ','
    assert delimiters[2].lexeme == ')'
    assert delimiters[3].lexeme == '{'
    assert delimiters[4].lexeme == '}'


def test_annotation_with_parameters():
    """Тест аннотации с параметрами"""
    source = '@SuppressWarnings("unchecked")'
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    
    # Ожидаем: @, (, )
    assert len(delimiters) == 3
    assert delimiters[0].lexeme == '@'
    assert delimiters[1].lexeme == '('
    assert delimiters[2].lexeme == ')'


def test_delimiter_positions():
    """Тест корректности позиций разделителей"""
    source = "( ) { }"
    
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
    
    assert delimiters[0].position.line == 1
    assert delimiters[0].position.column == 1
    
    assert delimiters[1].position.line == 1
    assert delimiters[1].position.column == 3
    
    assert delimiters[2].position.line == 1
    assert delimiters[2].position.column == 5
    
    assert delimiters[3].position.line == 1
    assert delimiters[3].position.column == 7


if __name__ == "__main__":
    # Запуск всех тестов
    test_all_delimiters()
    print("✓ test_all_delimiters")
    
    test_parentheses()
    print("✓ test_parentheses")
    
    test_braces()
    print("✓ test_braces")
    
    test_brackets()
    print("✓ test_brackets")
    
    test_semicolon()
    print("✓ test_semicolon")
    
    test_comma()
    print("✓ test_comma")
    
    test_at_symbol()
    print("✓ test_at_symbol")
    
    test_nested_delimiters()
    print("✓ test_nested_delimiters")
    
    test_method_declaration_delimiters()
    print("✓ test_method_declaration_delimiters")
    
    test_annotation_with_parameters()
    print("✓ test_annotation_with_parameters")
    
    test_delimiter_positions()
    print("✓ test_delimiter_positions")
    
    print("\n✅ Все тесты разделителей пройдены успешно!")
