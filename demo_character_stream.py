#!/usr/bin/env python3
"""
Демонстрационный скрипт для CharacterStream.

Этот скрипт демонстрирует работу класса CharacterStream,
показывая чтение символов с отслеживанием позиций.
"""

from src.character_stream import CharacterStream


def demo_basic_reading():
    """Демонстрация базового чтения символов"""
    print("=== Демонстрация базового чтения символов ===\n")
    
    source = "Hello\nWorld!"
    stream = CharacterStream(source)
    
    print(f"Исходный текст:\n{repr(source)}\n")
    print("Чтение символов с позициями:")
    
    while not stream.is_at_end():
        pos = stream.get_position()
        char = stream.advance()
        char_repr = repr(char) if char != '\n' else "'\\n'"
        print(f"  Позиция {pos}: {char_repr}")
    
    print()


def demo_peek_functionality():
    """Демонстрация функции peek"""
    print("=== Демонстрация функции peek ===\n")
    
    source = "ABC"
    stream = CharacterStream(source)
    
    print(f"Исходный текст: {repr(source)}\n")
    
    print("Просмотр символов без продвижения:")
    print(f"  peek(0): {repr(stream.peek(0))}")
    print(f"  peek(1): {repr(stream.peek(1))}")
    print(f"  peek(2): {repr(stream.peek(2))}")
    print(f"  peek(3): {repr(stream.peek(3))}")
    
    print(f"\nТекущая позиция: {stream.get_position()}")
    
    print("\nПродвижение на один символ:")
    char = stream.advance()
    print(f"  Прочитан: {repr(char)}")
    print(f"  Текущая позиция: {stream.get_position()}")
    
    print("\nПросмотр после продвижения:")
    print(f"  peek(0): {repr(stream.peek(0))}")
    print(f"  peek(1): {repr(stream.peek(1))}")
    print(f"  peek(2): {repr(stream.peek(2))}")
    
    print()


def demo_multiline_positions():
    """Демонстрация отслеживания позиций в многострочном тексте"""
    print("=== Демонстрация отслеживания позиций в многострочном тексте ===\n")
    
    source = "int x = 5;\nint y = 10;\nint z = x + y;"
    stream = CharacterStream(source)
    
    print(f"Исходный код Java:\n{source}\n")
    print("Позиции символов:")
    
    while not stream.is_at_end():
        pos = stream.get_position()
        char = stream.advance()
        
        if char == '\n':
            print(f"  [{pos.line}:{pos.column}] '\\n' (перевод строки)")
        elif char == ' ':
            print(f"  [{pos.line}:{pos.column}] ' ' (пробел)")
        else:
            print(f"  [{pos.line}:{pos.column}] '{char}'")
    
    print()


def demo_end_of_stream():
    """Демонстрация обработки конца потока"""
    print("=== Демонстрация обработки конца потока ===\n")
    
    source = "Hi"
    stream = CharacterStream(source)
    
    print(f"Исходный текст: {repr(source)}\n")
    
    # Читаем все символы
    while not stream.is_at_end():
        char = stream.advance()
        print(f"Прочитан: {repr(char)}")
    
    print(f"\nДостигнут конец потока: {stream.is_at_end()}")
    print(f"Попытка чтения после конца: {repr(stream.advance())}")
    print(f"Попытка просмотра после конца: {repr(stream.peek())}")
    
    print()


def main():
    """Главная функция"""
    print("\n" + "="*60)
    print("  Демонстрация работы CharacterStream")
    print("="*60 + "\n")
    
    demo_basic_reading()
    demo_peek_functionality()
    demo_multiline_positions()
    demo_end_of_stream()
    
    print("="*60)
    print("  Демонстрация завершена")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
