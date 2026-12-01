"""
Тесты для распознавания разделителей.
"""

import unittest
from src.lexer import Lexer
from src.token import TokenType


class TestDelimiters(unittest.TestCase):
    """Тесты распознавания разделителей Java."""

    def test_all_delimiters(self):
        source = "( ) { } [ ] ; , @"
        tokens = Lexer(source).tokenize()
        delimiter_tokens = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual(len(delimiter_tokens), 9)
        self.assertEqual(
            [t.lexeme for t in delimiter_tokens],
            ["(", ")", "{", "}", "[", "]", ";", ",", "@"],
        )

    def test_parentheses(self):
        tokens = Lexer("(a + b)").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["(", ")"])

    def test_braces(self):
        tokens = Lexer("{ int x = 5; }").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["{", ";", "}"])

    def test_brackets(self):
        tokens = Lexer("int[] array").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["[", "]"])

    def test_semicolon(self):
        tokens = Lexer("int x; int y;").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual(len(delimiters), 2)
        self.assertTrue(all(d.lexeme == ";" for d in delimiters))

    def test_comma(self):
        tokens = Lexer("int a, b, c").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual(len(delimiters), 2)
        self.assertTrue(all(d.lexeme == "," for d in delimiters))

    def test_at_symbol(self):
        tokens = Lexer("@Override").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["@"])

    def test_nested_delimiters(self):
        tokens = Lexer("array[i][j]").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["[", "]", "[", "]"])

    def test_method_declaration_delimiters(self):
        tokens = Lexer("public void method(int x, int y) { }").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["(", ",", ")", "{", "}"])

    def test_annotation_with_parameters(self):
        tokens = Lexer('@SuppressWarnings("unchecked")').tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([d.lexeme for d in delimiters], ["@", "(", ")"])

    def test_delimiter_positions(self):
        tokens = Lexer("( ) { }").tokenize()
        delimiters = [t for t in tokens if t.type == TokenType.DELIMITER]
        self.assertEqual([(d.position.line, d.position.column) for d in delimiters], [
            (1, 1), (1, 3), (1, 5), (1, 7)
        ])


if __name__ == "__main__":
    unittest.main()
