#!/usr/bin/env python3
"""
Демонстрация распознавания строковых и символьных литералов.
"""

from src.lexer import Lexer


def demo_strings():
    """Демонстрация строковых литералов"""
    print("=== Демонстрация строковых литералов ===\n")
    
    test_cases = [
        # Простые строки
        '"Hello, World!"',
        '"Java"',
        '""',  # Пустая строка
        
        # Строки с escape-последовательностями
        '"Line1\\nLine2"',
        '"Tab\\there"',
        '"Quote: \\"text\\""',
        '"Backslash: \\\\"',
        '"Single quote: \'"',
        
        # Строки с различными escape-последовательностями
        '"\\b\\f\\r\\n\\t"',
        
        # Строки с Unicode
        '"Unicode: \\u0041\\u0042\\u0043"',  # ABC
        '"Greek: \\u03B1\\u03B2\\u03B3"',    # αβγ
        '"Emoji: \\u263A"',                   # ☺
    ]
    
    for code in test_cases:
        print(f"Код: {code}")
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        for token in tokens:
            if token.type.name != 'EOF':
                print(f"  {token}")
                if token.value != token.lexeme:
                    print(f"    Интерпретированное значение: {repr(token.value)}")
        print()


def demo_chars():
    """Демонстрация символьных литералов"""
    print("\n=== Демонстрация символьных литералов ===\n")
    
    test_cases = [
        # Простые символы
        "'a'",
        "'Z'",
        "'0'",
        "'@'",
        
        # Символы с escape-последовательностями
        "'\\n'",
        "'\\t'",
        "'\\r'",
        "'\\\\'",
        "'\\''",
        "'\\\"'",
        
        # Unicode символы
        "'\\u0041'",  # A
        "'\\u03B1'",  # α
        "'\\u263A'",  # ☺
    ]
    
    for code in test_cases:
        print(f"Код: {code}")
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        for token in tokens:
            if token.type.name != 'EOF':
                print(f"  {token}")
                if token.value != token.lexeme:
                    print(f"    Интерпретированное значение: {repr(token.value)}")
        print()


def demo_mixed():
    """Демонстрация смешанного кода"""
    print("\n=== Демонстрация смешанного кода ===\n")
    
    code = '''
    String message = "Hello, World!";
    char letter = 'A';
    String escaped = "Line1\\nLine2\\tTabbed";
    char newline = '\\n';
    String unicode = "\\u0048\\u0065\\u006C\\u006C\\u006F";
    '''
    
    print(f"Код:\n{code}\n")
    print("Токены:")
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    
    for token in tokens:
        if token.type.name != 'EOF':
            print(f"  {token}")


if __name__ == "__main__":
    demo_strings()
    demo_chars()
    demo_mixed()
