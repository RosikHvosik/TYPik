"""
Модульные тесты для базовых структур данных токенов.
"""

import unittest
from src.token import Token, TokenType, Position


class TestToken(unittest.TestCase):
    """Тесты для Position, TokenType и Token."""

    def test_position_creation(self):
        pos = Position(line=5, column=10)
        self.assertEqual(pos.line, 5)
        self.assertEqual(pos.column, 10)

    def test_position_string_representation(self):
        pos = Position(line=3, column=7)
        self.assertEqual(str(pos), "3:7")

    def test_token_creation_keyword(self):
        token = Token(
            type=TokenType.KEYWORD,
            lexeme="class",
            value="class",
            position=Position(1, 1),
        )
        self.assertEqual(token.type, TokenType.KEYWORD)
        self.assertEqual(token.lexeme, "class")
        self.assertEqual(token.value, "class")
        self.assertEqual(token.position.line, 1)
        self.assertEqual(token.position.column, 1)

    def test_token_creation_identifier(self):
        token = Token(
            type=TokenType.IDENTIFIER,
            lexeme="myVar",
            value="myVar",
            position=Position(2, 5),
        )
        self.assertEqual(token.type, TokenType.IDENTIFIER)
        self.assertEqual(token.lexeme, "myVar")
        self.assertEqual(token.value, "myVar")

    def test_token_creation_integer_literal(self):
        token = Token(
            type=TokenType.INTEGER_LITERAL,
            lexeme="42",
            value=42,
            position=Position(3, 10),
        )
        self.assertEqual(token.type, TokenType.INTEGER_LITERAL)
        self.assertEqual(token.lexeme, "42")
        self.assertEqual(token.value, 42)

    def test_token_creation_float_literal(self):
        token = Token(
            type=TokenType.FLOATING_POINT_LITERAL,
            lexeme="3.14",
            value=3.14,
            position=Position(4, 1),
        )
        self.assertEqual(token.type, TokenType.FLOATING_POINT_LITERAL)
        self.assertEqual(token.lexeme, "3.14")
        self.assertEqual(token.value, 3.14)

    def test_token_creation_string_literal(self):
        token = Token(
            type=TokenType.STRING_LITERAL,
            lexeme='"Hello"',
            value="Hello",
            position=Position(5, 1),
        )
        self.assertEqual(token.type, TokenType.STRING_LITERAL)
        self.assertEqual(token.lexeme, '"Hello"')
        self.assertEqual(token.value, "Hello")

    def test_token_creation_char_literal(self):
        token = Token(
            type=TokenType.CHAR_LITERAL,
            lexeme="'A'",
            value="A",
            position=Position(6, 1),
        )
        self.assertEqual(token.type, TokenType.CHAR_LITERAL)
        self.assertEqual(token.lexeme, "'A'")
        self.assertEqual(token.value, "A")

    def test_token_creation_boolean_literal(self):
        token = Token(
            type=TokenType.BOOLEAN_LITERAL,
            lexeme="true",
            value=True,
            position=Position(7, 1),
        )
        self.assertEqual(token.type, TokenType.BOOLEAN_LITERAL)
        self.assertIs(token.value, True)

    def test_token_creation_null_literal(self):
        token = Token(
            type=TokenType.NULL_LITERAL,
            lexeme="null",
            value=None,
            position=Position(8, 1),
        )
        self.assertEqual(token.type, TokenType.NULL_LITERAL)
        self.assertIsNone(token.value)

    def test_token_creation_operator(self):
        token = Token(
            type=TokenType.OPERATOR,
            lexeme="==",
            value="==",
            position=Position(9, 5),
        )
        self.assertEqual(token.type, TokenType.OPERATOR)
        self.assertEqual(token.lexeme, "==")

    def test_token_creation_delimiter(self):
        token = Token(
            type=TokenType.DELIMITER,
            lexeme=";",
            value=";",
            position=Position(10, 1),
        )
        self.assertEqual(token.type, TokenType.DELIMITER)
        self.assertEqual(token.lexeme, ";")

    def test_token_creation_eof(self):
        token = Token(
            type=TokenType.EOF,
            lexeme="",
            value=None,
            position=Position(11, 1),
        )
        self.assertEqual(token.type, TokenType.EOF)
        self.assertEqual(token.lexeme, "")

    def test_token_string_representation_with_value(self):
        token = Token(
            type=TokenType.INTEGER_LITERAL,
            lexeme="42",
            value=42,
            position=Position(1, 1),
        )
        result = str(token)
        self.assertIn("INTEGER_LITERAL", result)
        self.assertIn("'42'", result)
        self.assertIn("42", result)
        self.assertIn("1:1", result)

    def test_token_string_representation_without_value(self):
        token = Token(
            type=TokenType.KEYWORD,
            lexeme="class",
            value="class",
            position=Position(1, 1),
        )
        result = str(token)
        self.assertIn("KEYWORD", result)
        self.assertIn("'class'", result)
        self.assertIn("1:1", result)

    def test_all_token_types_exist(self):
        expected_types = [
            "KEYWORD", "IDENTIFIER", "INTEGER_LITERAL", "FLOATING_POINT_LITERAL",
            "STRING_LITERAL", "CHAR_LITERAL", "BOOLEAN_LITERAL", "NULL_LITERAL",
            "OPERATOR", "DELIMITER", "EOF", "ERROR",
        ]
        for type_name in expected_types:
            self.assertTrue(hasattr(TokenType, type_name), f"TokenType.{type_name} не существует")


if __name__ == "__main__":
    unittest.main()
