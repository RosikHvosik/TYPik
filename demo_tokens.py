"""
Демонстрационный скрипт для создания и отображения токенов.
"""

from src.token import Token, TokenType, Position


def main():
    """Демонстрация создания различных типов токенов"""
    print("=== Демонстрация создания токенов ===\n")
    
    # Создание токена ключевого слова
    keyword_token = Token(
        type=TokenType.KEYWORD,
        lexeme="class",
        value="class",
        position=Position(1, 1)
    )
    print(f"Ключевое слово: {keyword_token}")
    
    # Создание токена идентификатора
    identifier_token = Token(
        type=TokenType.IDENTIFIER,
        lexeme="myVariable",
        value="myVariable",
        position=Position(1, 7)
    )
    print(f"Идентификатор: {identifier_token}")
    
    # Создание токена целочисленного литерала
    integer_token = Token(
        type=TokenType.INTEGER_LITERAL,
        lexeme="42",
        value=42,
        position=Position(2, 5)
    )
    print(f"Целое число: {integer_token}")
    
    # Создание токена литерала с плавающей точкой
    float_token = Token(
        type=TokenType.FLOATING_POINT_LITERAL,
        lexeme="3.14",
        value=3.14,
        position=Position(3, 10)
    )
    print(f"Число с плавающей точкой: {float_token}")
    
    # Создание токена строкового литерала
    string_token = Token(
        type=TokenType.STRING_LITERAL,
        lexeme='"Hello, World!"',
        value="Hello, World!",
        position=Position(4, 1)
    )
    print(f"Строка: {string_token}")
    
    # Создание токена символьного литерала
    char_token = Token(
        type=TokenType.CHAR_LITERAL,
        lexeme="'A'",
        value='A',
        position=Position(5, 1)
    )
    print(f"Символ: {char_token}")
    
    # Создание токена булева литерала
    boolean_token = Token(
        type=TokenType.BOOLEAN_LITERAL,
        lexeme="true",
        value=True,
        position=Position(6, 1)
    )
    print(f"Булево значение: {boolean_token}")
    
    # Создание токена null литерала
    null_token = Token(
        type=TokenType.NULL_LITERAL,
        lexeme="null",
        value=None,
        position=Position(7, 1)
    )
    print(f"Null: {null_token}")
    
    # Создание токена оператора
    operator_token = Token(
        type=TokenType.OPERATOR,
        lexeme="==",
        value="==",
        position=Position(8, 5)
    )
    print(f"Оператор: {operator_token}")
    
    # Создание токена разделителя
    delimiter_token = Token(
        type=TokenType.DELIMITER,
        lexeme=";",
        value=";",
        position=Position(8, 7)
    )
    print(f"Разделитель: {delimiter_token}")
    
    # Создание токена EOF
    eof_token = Token(
        type=TokenType.EOF,
        lexeme="",
        value=None,
        position=Position(9, 1)
    )
    print(f"Конец файла: {eof_token}")
    
    print("\n=== Демонстрация завершена ===")


if __name__ == "__main__":
    main()
