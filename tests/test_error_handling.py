"""
Модульные тесты для обработки ошибок лексического анализатора.

Проверяет:
- Обработку недопустимых символов
- Обработку незакрытых строковых литералов
- Обработку незакрытых символьных литералов
- Обработку недопустимых escape-последовательностей
- Обработку незакрытых многострочных комментариев
- Продолжение анализа после ошибки
- Формирование сообщений об ошибках с позициями
"""

import unittest
from src.lexer import Lexer, ErrorHandler
from src.token import TokenType


class TestErrorHandler(unittest.TestCase):
    """Тесты для класса ErrorHandler"""
    
    def test_error_handler_creation(self):
        """Проверка создания обработчика ошибок"""
        handler = ErrorHandler()
        assert not handler.has_errors()
        assert handler.get_errors() == []
    
    def test_report_single_error(self):
        """Проверка сообщения об одной ошибке"""
        handler = ErrorHandler()
        from src.token import Position
        
        handler.report_error("Test error", Position(1, 5))
        
        assert handler.has_errors()
        errors = handler.get_errors()
        assert len(errors) == 1
        assert "Lexical error at 1:5: Test error" in errors[0]
    
    def test_report_multiple_errors(self):
        """Проверка сообщения о нескольких ошибках"""
        handler = ErrorHandler()
        from src.token import Position
        
        handler.report_error("Error 1", Position(1, 1))
        handler.report_error("Error 2", Position(2, 5))
        handler.report_error("Error 3", Position(3, 10))
        
        assert handler.has_errors()
        errors = handler.get_errors()
        assert len(errors) == 3
    
    def test_clear_errors(self):
        """Проверка очистки ошибок"""
        handler = ErrorHandler()
        from src.token import Position
        
        handler.report_error("Test error", Position(1, 1))
        assert handler.has_errors()
        
        handler.clear_errors()
        assert not handler.has_errors()
        assert handler.get_errors() == []


class TestInvalidCharacters(unittest.TestCase):
    """Тесты для обработки недопустимых символов"""
    
    def test_invalid_character_hash(self):
        """Проверка обработки символа #"""
        lexer = Lexer("int x = 5; # comment")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 1
        assert "Invalid character '#'" in errors[0]
        assert "1:12" in errors[0]
    
    def test_invalid_character_backtick(self):
        """Проверка обработки символа `"""
        lexer = Lexer("int x = `5`;")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert "Invalid character '`'" in errors[0]
    
    def test_multiple_invalid_characters(self):
        """Проверка обработки нескольких недопустимых символов"""
        lexer = Lexer("int # x ` y;")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 2
        assert any("Invalid character '#'" in e for e in errors)
        assert any("Invalid character '`'" in e for e in errors)


class TestUnterminatedStringLiterals(unittest.TestCase):
    """Тесты для обработки незакрытых строковых литералов"""
    
    def test_unterminated_string_simple(self):
        """Проверка простого незакрытого строкового литерала"""
        lexer = Lexer('String s = "Hello')
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 1
        assert "Unterminated string literal" in errors[0]
        assert "1:12" in errors[0]
    
    def test_unterminated_string_with_newline(self):
        """Проверка незакрытого строкового литерала с переводом строки"""
        lexer = Lexer('String s = "Hello\nWorld')
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        assert "Unterminated string literal" in lexer.get_errors()[0]
    
    def test_unterminated_string_continues_analysis(self):
        """Проверка продолжения анализа после незакрытой строки"""
        lexer = Lexer('String bad = "unclosed\nint x = 42;')
        tokens = lexer.tokenize()
        
        # Должны найти токены после ошибки
        token_types = [t.type for t in tokens]
        assert TokenType.KEYWORD in token_types  # int
        assert TokenType.INTEGER_LITERAL in token_types  # 42
        
        # И должна быть ошибка
        assert lexer.has_errors()
        assert "Unterminated string literal" in lexer.get_errors()[0]


class TestUnterminatedCharLiterals(unittest.TestCase):
    """Тесты для обработки незакрытых символьных литералов"""
    
    def test_unterminated_char_simple(self):
        """Проверка простого незакрытого символьного литерала"""
        lexer = Lexer("char c = 'a")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 1
        assert "Unterminated character literal" in errors[0]
        assert "1:10" in errors[0]
    
    def test_unterminated_char_with_newline(self):
        """Проверка незакрытого символьного литерала с переводом строки"""
        lexer = Lexer("char c = 'a\n")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        assert "Unterminated character literal" in lexer.get_errors()[0]
    
    def test_unterminated_char_continues_analysis(self):
        """Проверка продолжения анализа после незакрытого символа"""
        lexer = Lexer("char bad = 'x\nboolean ok = true;")
        tokens = lexer.tokenize()
        
        # Должны найти токены после ошибки
        token_types = [t.type for t in tokens]
        assert TokenType.KEYWORD in token_types  # boolean
        assert TokenType.BOOLEAN_LITERAL in token_types  # true
        
        # И должна быть ошибка
        assert lexer.has_errors()
        assert "Unterminated character literal" in lexer.get_errors()[0]


class TestInvalidEscapeSequences(unittest.TestCase):
    """Тесты для обработки недопустимых escape-последовательностей"""
    
    def test_invalid_escape_in_string(self):
        """Проверка недопустимой escape-последовательности в строке"""
        lexer = Lexer(r'String s = "Hello\qWorld";')
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 1
        assert "Invalid escape sequence '\\q'" in errors[0]
        assert "string literal" in errors[0]
    
    def test_invalid_escape_in_char(self):
        """Проверка недопустимой escape-последовательности в символе"""
        lexer = Lexer(r"char c = '\k';")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 1
        assert "Invalid escape sequence '\\k'" in errors[0]
        assert "character literal" in errors[0]
    
    def test_multiple_invalid_escapes(self):
        """Проверка нескольких недопустимых escape-последовательностей"""
        lexer = Lexer(r'String s = "A\qB\zC";')
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 2
        assert any("\\q" in e for e in errors)
        assert any("\\z" in e for e in errors)
    
    def test_invalid_unicode_escape(self):
        """Проверка недопустимой unicode escape-последовательности"""
        lexer = Lexer(r'String s = "Unicode: \u12";')
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert "Invalid unicode escape sequence" in errors[0]
    
    def test_valid_escapes_no_error(self):
        """Проверка, что валидные escape-последовательности не вызывают ошибок"""
        lexer = Lexer(r'String s = "Hello\nWorld\t\r\\\"";')
        tokens = lexer.tokenize()
        
        assert not lexer.has_errors()


class TestUnterminatedComments(unittest.TestCase):
    """Тесты для обработки незакрытых многострочных комментариев"""
    
    def test_unterminated_comment_simple(self):
        """Проверка простого незакрытого комментария"""
        lexer = Lexer("int x = 5; /* comment")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 1
        assert "Unterminated multi-line comment" in errors[0]
        assert "1:12" in errors[0]
    
    def test_unterminated_comment_multiline(self):
        """Проверка незакрытого многострочного комментария"""
        lexer = Lexer("/* comment\nline 2\nline 3")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        assert "Unterminated multi-line comment" in lexer.get_errors()[0]
    
    def test_terminated_comment_no_error(self):
        """Проверка, что закрытый комментарий не вызывает ошибку"""
        lexer = Lexer("/* comment */ int x = 5;")
        tokens = lexer.tokenize()
        
        assert not lexer.has_errors()


class TestErrorRecovery(unittest.TestCase):
    """Тесты для проверки продолжения анализа после ошибок"""
    
    def test_continues_after_invalid_char(self):
        """Проверка продолжения после недопустимого символа"""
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
    
    def test_multiple_errors_collected(self):
        """Проверка сбора нескольких ошибок"""
        code = '''String s = "unclosed
char c = 'x;
int x = 5 # invalid
/* unclosed comment'''
        
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        # Должны быть все 4 ошибки
        assert lexer.has_errors()
        errors = lexer.get_errors()
        assert len(errors) == 4
        
        # Проверяем типы ошибок
        error_text = ' '.join(errors)
        assert "Unterminated string literal" in error_text
        assert "Unterminated character literal" in error_text
        assert "Invalid character" in error_text
        assert "Unterminated multi-line comment" in error_text
    
    def test_valid_tokens_after_errors(self):
        """Проверка, что валидные токены распознаются после ошибок"""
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


class TestErrorMessageFormat(unittest.TestCase):
    """Тесты для проверки формата сообщений об ошибках"""
    
    def test_error_message_contains_position(self):
        """Проверка, что сообщение об ошибке содержит позицию"""
        lexer = Lexer("int x = 5; # comment")
        tokens = lexer.tokenize()
        
        errors = lexer.get_errors()
        assert len(errors) == 1
        
        # Формат: "Lexical error at line:column: description"
        assert "Lexical error at" in errors[0]
        assert ":" in errors[0]
    
    def test_error_message_contains_description(self):
        """Проверка, что сообщение об ошибке содержит описание"""
        lexer = Lexer('String s = "unclosed')
        tokens = lexer.tokenize()
        
        errors = lexer.get_errors()
        assert "Unterminated string literal" in errors[0]
    
    def test_error_positions_are_accurate(self):
        """Проверка точности позиций в сообщениях об ошибках"""
        lexer = Lexer("int x = 5; # comment")
        tokens = lexer.tokenize()
        
        errors = lexer.get_errors()
        # Символ # находится на позиции 1:12
        assert "1:12" in errors[0]
    
    def test_multiline_error_positions(self):
        """Проверка позиций ошибок в многострочном коде"""
        code = '''int x = 5;
String s = "unclosed
boolean ok = true;'''
        
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        errors = lexer.get_errors()
        # Ошибка должна быть на строке 2
        assert "2:" in errors[0]


class TestEdgeCases(unittest.TestCase):
    """Тесты для граничных случаев"""
    
    def test_empty_string_no_errors(self):
        """Проверка, что пустая строка не вызывает ошибок"""
        lexer = Lexer("")
        tokens = lexer.tokenize()
        
        assert not lexer.has_errors()
        assert len(tokens) == 1  # Только EOF
        assert tokens[0].type == TokenType.EOF
    
    def test_only_whitespace_no_errors(self):
        """Проверка, что только пробелы не вызывают ошибок"""
        lexer = Lexer("   \n\t  \n  ")
        tokens = lexer.tokenize()
        
        assert not lexer.has_errors()
        assert len(tokens) == 1  # Только EOF
    
    def test_only_comments_no_errors(self):
        """Проверка, что только комментарии не вызывают ошибок"""
        lexer = Lexer("// comment\n/* another comment */")
        tokens = lexer.tokenize()
        
        assert not lexer.has_errors()
        assert len(tokens) == 1  # Только EOF
    
    def test_error_at_end_of_file(self):
        """Проверка ошибки в конце файла"""
        lexer = Lexer("int x = 5; #")
        tokens = lexer.tokenize()
        
        assert lexer.has_errors()
        assert "Invalid character" in lexer.get_errors()[0]


if __name__ == "__main__":
    unittest.main()
