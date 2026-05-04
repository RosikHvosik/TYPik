#!/usr/bin/env python3
"""
Демонстрационный скрипт для базового Lexer.

Этот скрипт демонстрирует работу лексического анализатора
с распознаванием ключевых слов и идентификаторов.
"""

from src.lexer import Lexer


def demo_basic_tokenization():
    """Демонстрация базовой токенизации"""
    print("=" * 60)
    print("Демонстрация базового Lexer")
    print("=" * 60)
    
    # Пример 1: Простые ключевые слова
    print("\n1. Простые ключевые слова:")
    source1 = "class public void if while"
    print(f"Исходный код: {source1}")
    lexer1 = Lexer(source1)
    tokens1 = lexer1.tokenize()
    print("Токены:")
    for token in tokens1:
        print(f"  {token}")
    
    # Пример 2: Идентификаторы
    print("\n2. Идентификаторы:")
    source2 = "myVariable userName _private $value"
    print(f"Исходный код: {source2}")
    lexer2 = Lexer(source2)
    tokens2 = lexer2.tokenize()
    print("Токены:")
    for token in tokens2:
        print(f"  {token}")
    
    # Пример 3: Смешанные ключевые слова и идентификаторы
    print("\n3. Смешанные ключевые слова и идентификаторы:")
    source3 = "public class MyClass extends BaseClass"
    print(f"Исходный код: {source3}")
    lexer3 = Lexer(source3)
    tokens3 = lexer3.tokenize()
    print("Токены:")
    for token in tokens3:
        print(f"  {token}")
    
    # Пример 4: Все ключевые слова Java
    print("\n4. Все 50 ключевых слов Java:")
    keywords = [
        'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch',
        'char', 'class', 'const', 'continue', 'default', 'do', 'double',
        'else', 'enum', 'extends', 'final', 'finally', 'float', 'for',
        'goto', 'if', 'implements', 'import', 'instanceof', 'int',
        'interface', 'long', 'native', 'new', 'package', 'private',
        'protected', 'public', 'return', 'short', 'static', 'strictfp',
        'super', 'switch', 'synchronized', 'this', 'throw', 'throws',
        'transient', 'try', 'void', 'volatile', 'while'
    ]
    source4 = " ".join(keywords)
    print(f"Исходный код: {source4[:60]}...")
    lexer4 = Lexer(source4)
    tokens4 = lexer4.tokenize()
    keyword_tokens = [t for t in tokens4 if t.type.name == 'KEYWORD']
    print(f"Распознано ключевых слов: {len(keyword_tokens)}")
    print(f"Ожидалось: {len(keywords)}")
    print(f"Все ключевые слова распознаны: {len(keyword_tokens) == len(keywords)}")
    
    # Пример 5: Чувствительность к регистру
    print("\n5. Чувствительность к регистру:")
    source5 = "class Class CLASS"
    print(f"Исходный код: {source5}")
    lexer5 = Lexer(source5)
    tokens5 = lexer5.tokenize()
    print("Токены:")
    for token in tokens5:
        print(f"  {token}")
    
    # Пример 6: Проверка EOF токена
    print("\n6. Проверка EOF токена:")
    source6 = "public void"
    print(f"Исходный код: {source6}")
    lexer6 = Lexer(source6)
    tokens6 = lexer6.tokenize()
    print("Токены:")
    for token in tokens6:
        print(f"  {token}")
    eof_token = tokens6[-1]
    print(f"\nПоследний токен - EOF: {eof_token.type.name == 'EOF'}")
    
    # Пример 7: Многострочный код
    print("\n7. Многострочный код:")
    source7 = """public class HelloWorld
    private int value
    void main"""
    print(f"Исходный код:\n{source7}")
    lexer7 = Lexer(source7)
    tokens7 = lexer7.tokenize()
    print("Токены:")
    for token in tokens7:
        print(f"  {token}")
    
    # Пример 8: Булевы литералы
    print("\n8. Булевы литералы:")
    source8 = "boolean flag = true; boolean active = false;"
    print(f"Исходный код: {source8}")
    lexer8 = Lexer(source8)
    tokens8 = lexer8.tokenize()
    print("Токены:")
    for token in tokens8:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 9: Null литерал
    print("\n9. Null литерал:")
    source9 = "String name = null; Object obj = null;"
    print(f"Исходный код: {source9}")
    lexer9 = Lexer(source9)
    tokens9 = lexer9.tokenize()
    print("Токены:")
    for token in tokens9:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 10: Булевы и null литералы в выражениях
    print("\n10. Булевы и null литералы в выражениях:")
    source10 = "if (x == null && flag == true) return false;"
    print(f"Исходный код: {source10}")
    lexer10 = Lexer(source10)
    tokens10 = lexer10.tokenize()
    print("Токены:")
    for token in tokens10:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    print("\n" + "=" * 60)
    print("Демонстрация завершена!")
    print("=" * 60)


if __name__ == "__main__":
    demo_basic_tokenization()
