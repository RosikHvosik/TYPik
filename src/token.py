"""
Базовые структуры данных для лексического анализатора Java.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Any


class TokenType(Enum):
    """Типы токенов Java"""
    # Ключевые слова
    KEYWORD = "KEYWORD"
    
    # Идентификаторы и литералы
    IDENTIFIER = "IDENTIFIER"
    INTEGER_LITERAL = "INTEGER_LITERAL"
    FLOATING_POINT_LITERAL = "FLOATING_POINT_LITERAL"
    STRING_LITERAL = "STRING_LITERAL"
    CHAR_LITERAL = "CHAR_LITERAL"
    BOOLEAN_LITERAL = "BOOLEAN_LITERAL"
    NULL_LITERAL = "NULL_LITERAL"
    
    # Операторы и разделители
    OPERATOR = "OPERATOR"
    DELIMITER = "DELIMITER"
    
    # Специальные
    EOF = "EOF"
    ERROR = "ERROR"


@dataclass
class Position:
    """Позиция токена в исходном коде"""
    line: int
    column: int
    
    def __str__(self) -> str:
        return f"{self.line}:{self.column}"


@dataclass
class Token:
    """Представление токена"""
    type: TokenType
    lexeme: str  # Текстовое представление
    value: Any  # Интерпретированное значение (для литералов)
    position: Position
    
    def __str__(self) -> str:
        if self.value is not None and self.value != self.lexeme:
            return f"{self.type.name}('{self.lexeme}', {self.value}) at {self.position}"
        return f"{self.type.name}('{self.lexeme}') at {self.position}"
