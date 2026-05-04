#!/usr/bin/env python3
"""
CLI инструмент для токенизации Java кода.

Использование:
    python3 java_tokenize.py "public class MyClass"
    python3 java_tokenize.py -f input.java
    python3 java_tokenize.py --format json "int x = 5;"
    echo "void main()" | python3 java_tokenize.py
"""

import sys
import argparse
import json
from src.lexer import Lexer
from src.token import Token


def format_token_text(token: Token, verbose: bool = False) -> str:
    """
    Форматировать токен в текстовом виде.
    
    Args:
        token: Токен для форматирования
        verbose: Включить подробную информацию с позициями
    
    Returns:
        Строковое представление токена
    """
    if verbose:
        return str(token)
    else:
        # Краткий формат без позиций
        if token.value is not None and token.value != token.lexeme:
            return f"{token.type.name}('{token.lexeme}', {token.value})"
        return f"{token.type.name}('{token.lexeme}')"


def format_token_json(token: Token) -> dict:
    """
    Форматировать токен в JSON-совместимый словарь.
    
    Args:
        token: Токен для форматирования
    
    Returns:
        Словарь с данными токена
    """
    return {
        "type": token.type.name,
        "lexeme": token.lexeme,
        "value": token.value,
        "position": {
            "line": token.position.line,
            "column": token.position.column
        }
    }


def tokenize_code(source: str, output_format: str = 'text', 
                  errors_only: bool = False, verbose: bool = False):
    """
    Токенизировать исходный код и вывести результаты.
    
    Args:
        source: Исходный код Java
        output_format: Формат вывода ('text' или 'json')
        errors_only: Выводить только ошибки
        verbose: Выводить подробную информацию с позициями
    """
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    
    # Если запрошен только вывод ошибок
    if errors_only:
        if lexer.has_errors():
            if output_format == 'json':
                errors_data = {
                    "errors": lexer.get_errors(),
                    "error_count": len(lexer.get_errors())
                }
                print(json.dumps(errors_data, ensure_ascii=False, indent=2))
            else:
                print("Ошибки лексического анализа:")
                for error in lexer.get_errors():
                    print(f"  {error}")
        else:
            if output_format == 'json':
                print(json.dumps({"errors": [], "error_count": 0}, indent=2))
            else:
                print("Ошибок не обнаружено")
        return
    
    # Вывод токенов в зависимости от формата
    if output_format == 'json':
        output_data = {
            "tokens": [format_token_json(token) for token in tokens],
            "token_count": len(tokens),
            "source_length": len(source)
        }
        
        if lexer.has_errors():
            output_data["errors"] = lexer.get_errors()
            output_data["error_count"] = len(lexer.get_errors())
        
        print(json.dumps(output_data, ensure_ascii=False, indent=2))
    
    else:  # text format
        if verbose:
            print(f"Исходный код ({len(source)} символов):")
            print("-" * 60)
            print(source)
            print("-" * 60)
            print(f"\nНайдено токенов: {len(tokens)}")
            print("-" * 60)
        
        for token in tokens:
            print(format_token_text(token, verbose))
        
        if lexer.has_errors():
            print("\nОшибки лексического анализа:")
            for error in lexer.get_errors():
                print(f"  {error}")


def main():
    """Главная функция CLI"""
    parser = argparse.ArgumentParser(
        description='Лексический анализатор Java кода',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  # Токенизация строки кода
  %(prog)s "public class MyClass { }"
  
  # Токенизация файла
  %(prog)s -f input.java
  
  # Вывод в формате JSON
  %(prog)s --format json "int x = 5;"
  
  # Подробный вывод с позициями
  %(prog)s --verbose "int x = 5;"
  
  # Вывод только ошибок
  %(prog)s --errors-only -f buggy.java
  
  # Чтение из stdin
  echo "void main()" | %(prog)s
  
  # Комбинация опций
  %(prog)s -f input.java --format json --verbose
        """
    )
    
    # Позиционный аргумент для кода
    parser.add_argument(
        'code',
        nargs='?',
        help='Исходный код Java для токенизации'
    )
    
    # Опция для чтения из файла
    parser.add_argument(
        '-f', '--file',
        metavar='FILE',
        help='Файл с исходным кодом Java'
    )
    
    # Опция для формата вывода
    parser.add_argument(
        '--format',
        choices=['text', 'json'],
        default='text',
        help='Формат вывода токенов (по умолчанию: text)'
    )
    
    # Опция для вывода только ошибок
    parser.add_argument(
        '--errors-only',
        action='store_true',
        help='Выводить только ошибки лексического анализа'
    )
    
    # Опция для подробного вывода
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Подробный вывод с позициями токенов'
    )
    
    args = parser.parse_args()
    
    # Определить источник кода
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                source = f.read()
        except FileNotFoundError:
            print(f"Ошибка: Файл '{args.file}' не найден", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Ошибка при чтении файла: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.code:
        source = args.code
    elif not sys.stdin.isatty():
        # Чтение из stdin
        source = sys.stdin.read()
    else:
        parser.print_help()
        sys.exit(1)
    
    # Токенизировать и вывести результаты
    tokenize_code(source, args.format, args.errors_only, args.verbose)


if __name__ == "__main__":
    main()
