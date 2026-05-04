#!/usr/bin/env python3
"""
Демонстрация распознавания разделителей в Java коде.
"""

from src.lexer import Lexer


def demo_delimiters():
    """Демонстрация распознавания различных разделителей"""
    
    # Примеры Java кода с различными разделителями
    test_cases = [
        # Круглые скобки
        ("(a + b)", "Круглые скобки - группировка выражений"),
        ("method()", "Круглые скобки - вызов метода без параметров"),
        ("method(a, b, c)", "Круглые скобки - вызов метода с параметрами"),
        
        # Фигурные скобки
        ("{ int x = 5; }", "Фигурные скобки - блок кода"),
        ("class MyClass { }", "Фигурные скобки - тело класса"),
        
        # Квадратные скобки
        ("int[] array", "Квадратные скобки - объявление массива"),
        ("array[0]", "Квадратные скобки - доступ к элементу массива"),
        ("int[][] matrix", "Квадратные скобки - многомерный массив"),
        
        # Точка с запятой
        ("int x;", "Точка с запятой - завершение объявления"),
        ("x = 5;", "Точка с запятой - завершение присваивания"),
        ("method(); return;", "Точка с запятой - несколько операторов"),
        
        # Запятая
        ("int a, b, c", "Запятая - множественное объявление"),
        ("method(a, b, c)", "Запятая - разделение параметров"),
        ("for (int i = 0, j = 10; i < j; i++, j--)", "Запятая - в цикле for"),
        
        # Символ @
        ("@Override", "@ - аннотация Override"),
        ("@Deprecated", "@ - аннотация Deprecated"),
        ("@SuppressWarnings(\"unchecked\")", "@ - аннотация с параметром"),
        
        # Комбинированные примеры
        ("public void method(int x, int y) { }", "Все разделители в объявлении метода"),
        ("int[] arr = {1, 2, 3};", "Массив с инициализацией"),
        ("@Test public void test() { assert(true); }", "Аннотированный метод"),
        ("list.get(0);", "Вызов метода с индексом"),
        
        # Вложенные структуры
        ("((a + b) * (c - d))", "Вложенные круглые скобки"),
        ("{ { int x = 5; } }", "Вложенные фигурные скобки"),
        ("array[i][j]", "Вложенные квадратные скобки"),
        
        # Реальные примеры Java кода
        ("public class Test { }", "Простой класс"),
        ("public static void main(String[] args) { }", "Метод main"),
        ("for (int i = 0; i < 10; i++) { System.out.println(i); }", "Цикл for"),
    ]
    
    print("=" * 80)
    print("ДЕМОНСТРАЦИЯ РАСПОЗНАВАНИЯ РАЗДЕЛИТЕЛЕЙ")
    print("=" * 80)
    print()
    
    for code, description in test_cases:
        print(f"Описание: {description}")
        print(f"Код: {code}")
        print("-" * 80)
        
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        # Выводим токены (кроме EOF)
        for token in tokens:
            if token.type.name != 'EOF':
                print(f"  {token}")
        
        print()
    
    # Демонстрация всех разделителей
    print("=" * 80)
    print("ВСЕ РАЗДЕЛИТЕЛИ JAVA")
    print("=" * 80)
    print()
    
    all_delimiters = "( ) { } [ ] ; , @"
    print(f"Код: {all_delimiters}")
    print("-" * 80)
    
    lexer = Lexer(all_delimiters)
    tokens = lexer.tokenize()
    
    delimiter_tokens = [t for t in tokens if t.type.name == 'DELIMITER']
    print(f"Найдено разделителей: {len(delimiter_tokens)}")
    print("Разделители:")
    for token in delimiter_tokens:
        print(f"  '{token.lexeme}' at {token.position}")
    print()
    
    # Статистика по разделителям
    print("=" * 80)
    print("СТАТИСТИКА ИСПОЛЬЗОВАНИЯ РАЗДЕЛИТЕЛЕЙ")
    print("=" * 80)
    print()
    
    complex_code = """
    @Override
    public int[] calculate(int a, int b) {
        int[] result = new int[2];
        result[0] = a + b;
        result[1] = a - b;
        return result;
    }
    """
    
    print("Анализируемый код:")
    print(complex_code)
    print("-" * 80)
    
    lexer = Lexer(complex_code)
    tokens = lexer.tokenize()
    
    delimiter_tokens = [t for t in tokens if t.type.name == 'DELIMITER']
    delimiter_counts = {}
    
    for token in delimiter_tokens:
        delimiter_counts[token.lexeme] = delimiter_counts.get(token.lexeme, 0) + 1
    
    print("Статистика разделителей:")
    for delimiter, count in sorted(delimiter_counts.items()):
        print(f"  '{delimiter}': {count} раз(а)")
    print()


if __name__ == "__main__":
    demo_delimiters()
