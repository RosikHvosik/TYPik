#!/usr/bin/env python3
"""
Демонстрационный скрипт для распознавания числовых литералов.

Этот скрипт демонстрирует работу лексического анализатора
с различными форматами числовых литералов Java.
"""

from src.lexer import Lexer


def demo_numeric_literals():
    """Демонстрация распознавания числовых литералов"""
    print("=" * 60)
    print("Демонстрация распознавания числовых литералов")
    print("=" * 60)
    
    # Пример 1: Десятичные целые числа
    print("\n1. Десятичные целые числа:")
    source1 = "0 42 123 1000"
    print(f"Исходный код: {source1}")
    lexer1 = Lexer(source1)
    tokens1 = lexer1.tokenize()
    print("Токены:")
    for token in tokens1:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 2: Шестнадцатеричные числа
    print("\n2. Шестнадцатеричные числа:")
    source2 = "0xFF 0x1A2B 0X00 0xDEADBEEF"
    print(f"Исходный код: {source2}")
    lexer2 = Lexer(source2)
    tokens2 = lexer2.tokenize()
    print("Токены:")
    for token in tokens2:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 3: Двоичные числа
    print("\n3. Двоичные числа:")
    source3 = "0b1010 0B1111 0b0 0b11110000"
    print(f"Исходный код: {source3}")
    lexer3 = Lexer(source3)
    tokens3 = lexer3.tokenize()
    print("Токены:")
    for token in tokens3:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 4: Восьмеричные числа
    print("\n4. Восьмеричные числа:")
    source4 = "0777 0123 0 077"
    print(f"Исходный код: {source4}")
    lexer4 = Lexer(source4)
    tokens4 = lexer4.tokenize()
    print("Токены:")
    for token in tokens4:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 5: Long суффиксы
    print("\n5. Long суффиксы (L/l):")
    source5 = "123L 456l 0xFFL 0b1010L"
    print(f"Исходный код: {source5}")
    lexer5 = Lexer(source5)
    tokens5 = lexer5.tokenize()
    print("Токены:")
    for token in tokens5:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 6: Числа с плавающей точкой
    print("\n6. Числа с плавающей точкой:")
    source6 = "3.14 0.5 123.456 .5"
    print(f"Исходный код: {source6}")
    lexer6 = Lexer(source6)
    tokens6 = lexer6.tokenize()
    print("Токены:")
    for token in tokens6:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 7: Числа с экспонентой
    print("\n7. Числа с экспонентой:")
    source7 = "1.5e10 2E-5 3.14e+2 1e10"
    print(f"Исходный код: {source7}")
    lexer7 = Lexer(source7)
    tokens7 = lexer7.tokenize()
    print("Токены:")
    for token in tokens7:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 8: Float/Double суффиксы
    print("\n8. Float/Double суффиксы (F/f/D/d):")
    source8 = "3.14f 1.0F 2.5d 3.0D 0f"
    print(f"Исходный код: {source8}")
    lexer8 = Lexer(source8)
    tokens8 = lexer8.tokenize()
    print("Токены:")
    for token in tokens8:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 9: Подчеркивания в числах
    print("\n9. Подчеркивания в числах:")
    source9 = "100_000 0xFF_FF 0b1111_0000 3.14_15_92"
    print(f"Исходный код: {source9}")
    lexer9 = Lexer(source9)
    tokens9 = lexer9.tokenize()
    print("Токены:")
    for token in tokens9:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    # Пример 10: Смешанные числа в коде
    print("\n10. Смешанные числа в коде:")
    source10 = "int x 42 float y 3.14f long z 100L"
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
    demo_numeric_literals()
