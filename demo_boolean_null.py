#!/usr/bin/env python3
"""
Демонстрация распознавания булевых и null литералов.

Этот скрипт показывает, как лексер распознает true, false и null.
"""

from src.lexer import Lexer


def demo_boolean_null_literals():
    """Демонстрация распознавания булевых и null литералов"""
    
    print("=" * 60)
    print("Демонстрация распознавания булевых и null литералов")
    print("=" * 60)
    print()
    
    # Примеры Java кода с булевыми и null литералами
    test_cases = [
        # Простые булевы литералы
        ("true", "Булев литерал true"),
        ("false", "Булев литерал false"),
        ("null", "Null литерал"),
        
        # В контексте
        ("boolean flag = true;", "Объявление с true"),
        ("if (false) { }", "Условие с false"),
        ("String str = null;", "Присваивание null"),
        
        # Множественные литералы
        ("true false null", "Несколько литералов"),
        ("boolean a = true, b = false;", "Несколько переменных"),
        
        # Не путать с идентификаторами
        ("trueValue", "Идентификатор, начинающийся с true"),
        ("falsehood", "Идентификатор, начинающийся с false"),
        ("nullable", "Идентификатор, начинающийся с null"),
        
        # Комбинации
        ("return true;", "Возврат true"),
        ("return false;", "Возврат false"),
        ("return null;", "Возврат null"),
        
        # Логические выражения
        ("true && false", "Логическое И"),
        ("true || false", "Логическое ИЛИ"),
        ("!true", "Логическое НЕ"),
        
        # Сравнения с null
        ("x == null", "Сравнение с null"),
        ("x != null", "Неравенство с null"),
    ]
    
    for source, description in test_cases:
        print(f"Тест: {description}")
        print(f"Исходный код: {source}")
        print()
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        print("Токены:")
        for token in tokens:
            if token.type.name != 'EOF':
                print(f"  {token}")
        
        print()
        print("-" * 60)
        print()


def demo_edge_cases():
    """Демонстрация граничных случаев"""
    
    print("=" * 60)
    print("Граничные случаи")
    print("=" * 60)
    print()
    
    edge_cases = [
        # Регистрозависимость
        ("True", "True с заглавной буквы (идентификатор)"),
        ("FALSE", "FALSE заглавными (идентификатор)"),
        ("NULL", "NULL заглавными (идентификатор)"),
        ("Null", "Null с заглавной буквы (идентификатор)"),
        
        # Части слов
        ("truely", "Слово, содержащее true"),
        ("falsehood", "Слово, содержащее false"),
        ("nullify", "Слово, содержащее null"),
    ]
    
    for source, description in edge_cases:
        print(f"Тест: {description}")
        print(f"Исходный код: {source}")
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        print("Токены:")
        for token in tokens:
            if token.type.name != 'EOF':
                print(f"  {token}")
        
        print()
        print("-" * 60)
        print()


def demo_java_code():
    """Демонстрация на реальном Java коде"""
    
    print("=" * 60)
    print("Реальный Java код")
    print("=" * 60)
    print()
    
    java_code = """
public class BooleanExample {
    private boolean isActive = true;
    private boolean isDeleted = false;
    private String name = null;
    
    public boolean check() {
        if (isActive && !isDeleted) {
            return true;
        }
        return false;
    }
    
    public boolean isNull() {
        return name == null;
    }
}
"""
    
    print("Java код:")
    print(java_code)
    print()
    
    lexer = Lexer(java_code)
    tokens = lexer.tokenize()
    
    print("Токены (только булевы и null литералы):")
    for token in tokens:
        if token.type.name in ('BOOLEAN_LITERAL', 'NULL_LITERAL'):
            print(f"  {token}")
    
    print()


if __name__ == "__main__":
    demo_boolean_null_literals()
    demo_edge_cases()
    demo_java_code()
    
    print("=" * 60)
    print("Демонстрация завершена!")
    print("=" * 60)
