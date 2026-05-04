#!/usr/bin/env python3
"""
Демонстрация обработки ошибок лексического анализатора.

Этот скрипт показывает, как лексер обрабатывает различные типы ошибок:
- Недопустимые символы
- Незакрытые строковые литералы
- Незакрытые символьные литералы
- Недопустимые escape-последовательности
- Незакрытые многострочные комментарии
"""

from src.lexer import Lexer


def demo_error(description: str, code: str):
    """Демонстрация обработки ошибки"""
    print(f"\n{'='*60}")
    print(f"Тест: {description}")
    print(f"{'='*60}")
    print(f"Исходный код:\n{code}")
    print(f"\n{'-'*60}")
    
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    
    print(f"Токены:")
    for token in tokens:
        if token.type.name != 'EOF':
            print(f"  {token}")
    
    if lexer.has_errors():
        print(f"\nОшибки:")
        for error in lexer.get_errors():
            print(f"  {error}")
    else:
        print(f"\nОшибок не обнаружено")


def main():
    print("Демонстрация обработки ошибок лексического анализатора Java")
    print("="*60)
    
    # 1. Недопустимый символ
    demo_error(
        "Недопустимый символ",
        "int x = 5; # это не Java комментарий"
    )
    
    # 2. Незакрытый строковый литерал
    demo_error(
        "Незакрытый строковый литерал",
        'String s = "Hello World'
    )
    
    # 3. Незакрытый символьный литерал
    demo_error(
        "Незакрытый символьный литерал",
        "char c = 'a"
    )
    
    # 4. Недопустимая escape-последовательность в строке
    demo_error(
        "Недопустимая escape-последовательность в строке",
        r'String s = "Hello\qWorld";'
    )
    
    # 5. Недопустимая escape-последовательность в символе
    demo_error(
        "Недопустимая escape-последовательность в символе",
        r"char c = '\k';"
    )
    
    # 6. Незакрытый многострочный комментарий
    demo_error(
        "Незакрытый многострочный комментарий",
        "int x = 5; /* это комментарий без закрытия"
    )
    
    # 7. Множественные ошибки в одном коде
    demo_error(
        "Множественные ошибки",
        '''String s = "unclosed string
char c = 'x;
int x = 5 # invalid char
/* unclosed comment'''
    )
    
    # 8. Код с ошибками, но продолжающий анализ
    demo_error(
        "Продолжение анализа после ошибок",
        '''int valid = 42;
String bad = "unclosed
int alsoValid = 100;
char badChar = 'x;
boolean ok = true;'''
    )
    
    # 9. Недопустимая unicode последовательность
    demo_error(
        "Недопустимая unicode последовательность",
        r'String s = "Unicode: \u12";'  # Недостаточно hex цифр
    )
    
    # 10. Смешанные валидные и невалидные конструкции
    demo_error(
        "Смешанные валидные и невалидные конструкции",
        '''public class Test {
    String valid = "Hello";
    String invalid = "Unclosed
    int number = 42;
    char bad = 'x;
    /* Comment without close
    boolean flag = true;
}'''
    )


if __name__ == "__main__":
    main()
