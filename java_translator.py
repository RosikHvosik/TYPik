#!/usr/bin/env python3
"""
Единый CLI-инструмент транслятора Java в Python (Этапы 1–5).

Поддерживаемые этапы (--stage):
  lex       — лексический анализ (поток токенов)
  parse     — синтаксический анализ (AST)
  semantic  — семантический анализ (таблица символов, типы и проверки)
  ir        — генерация промежуточного представления (IR)
  python    — генерация целевого кода на Python (по умолчанию)
"""

import argparse
import json
import sys
from typing import Optional
from src.ast_nodes import ast_to_dict, format_ast
from src.codegen import PythonCodeGenerator
from src.ir_generator import IRGenerator
from src.ir_nodes import format_ir, ir_to_dict
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.token import Token


def _token_to_dict(token: Token) -> dict:
    return {
        "type": token.type.name,
        "lexeme": token.lexeme,
        "value": token.value,
        "position": {"line": token.position.line, "column": token.position.column},
    }


def _print_errors(stage_name: str, errors: list, output_format: str) -> None:
    if output_format == "json":
        print(json.dumps({"stage": stage_name, "errors": errors, "error_count": len(errors)},
                         ensure_ascii=False, indent=2))
    elif errors:
        for err in errors:
            print(err, file=sys.stderr)
    else:
        print("Ошибок не обнаружено")


def run_pipeline(
    source: str,
    stage: str = "python",
    output_format: str = "text",
    errors_only: bool = False,
    output_file: Optional[str] = None,
) -> int:
    """Запустить конвейер трансляции до указанного этапа. Возвращает код возврата."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    lex_errors = lexer.get_errors()

    if stage == "lex":
        if errors_only:
            _print_errors("lexical", lex_errors, output_format)
            return 1 if lex_errors else 0
        if output_format == "json":
            print(json.dumps({
                "stage": "lex",
                "tokens": [_token_to_dict(t) for t in tokens],
                "token_count": len(tokens),
                "errors": lex_errors,
            }, ensure_ascii=False, indent=2))
        else:
            for tok in tokens:
                print(tok)
            if lex_errors:
                print("\nОшибки лексического анализа:", file=sys.stderr)
                for err in lex_errors:
                    print(f"  {err}", file=sys.stderr)
        return 1 if lex_errors else 0

    parser = Parser(tokens)
    ast = parser.parse()
    parse_errors = parser.get_errors()

    if stage == "parse":
        all_errors = lex_errors + parse_errors
        if errors_only:
            _print_errors("syntax", all_errors, output_format)
            return 1 if all_errors else 0
        if output_format == "json":
            print(json.dumps({
                "stage": "parse",
                "ast": ast_to_dict(ast),
                "errors": all_errors,
            }, ensure_ascii=False, indent=2))
        else:
            print(format_ast(ast))
            if all_errors:
                print("\nОшибки анализа:", file=sys.stderr)
                for err in all_errors:
                    print(f"  {err}", file=sys.stderr)
        return 1 if all_errors else 0

    analyzer = SemanticAnalyzer()
    sem_result = analyzer.analyze(ast)
    all_errors = lex_errors + parse_errors + sem_result.errors

    if stage == "semantic":
        if errors_only:
            _print_errors("semantic", all_errors, output_format)
            return 1 if all_errors else 0
        if output_format == "json":
            payload = sem_result.to_dict()
            payload["stage"] = "semantic"
            payload["errors"] = all_errors
            payload["error_count"] = len(all_errors)
            payload["ast"] = ast_to_dict(ast)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            summary = sem_result.to_dict()
            print("=== AST (с выведенными типами) ===")
            print(format_ast(ast))
            print("\n=== Таблица символов (пользовательские типы) ===")
            for cname, cdata in summary["classes"].items():
                print(f"{cdata['kind']} {cname} (extends {cdata['superclass']})")
                for fname, ftype in cdata["fields"].items():
                    print(f"  field {fname}: {ftype}")
                for mlist in cdata["methods"].values():
                    for m in mlist:
                        print(f"  method {m['signature']} -> {m['return_type']}")
            if all_errors:
                print("\n=== Ошибки анализа ===", file=sys.stderr)
                for err in all_errors:
                    print(f"  {err}", file=sys.stderr)
            else:
                print("\nСемантических и синтаксических ошибок не обнаружено.")
        return 1 if all_errors else 0

    ir_program = IRGenerator(sem_result).generate()
    if stage == "ir":
        if errors_only:
            _print_errors("ir", all_errors, output_format)
            return 1 if all_errors else 0
        if output_format == "json":
            print(json.dumps({
                "stage": "ir",
                "ir": ir_to_dict(ir_program),
                "errors": all_errors,
                "error_count": len(all_errors),
            }, ensure_ascii=False, indent=2))
        else:
            print("=== IR (Промежуточное представление) ===")
            print(format_ir(ir_program))
            if all_errors:
                print("\n=== Ошибки предыдущих этапов ===", file=sys.stderr)
                for err in all_errors:
                    print(f"  {err}", file=sys.stderr)
        return 1 if all_errors else 0

    # Этап 5: генерация кода Python
    if errors_only:
        _print_errors("python", all_errors, output_format)
        return 1 if all_errors else 0

    if all_errors:
        for err in all_errors:
            print(err, file=sys.stderr)
        return 1

    py_code = PythonCodeGenerator(ir_program).generate()
    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(py_code)

    if output_format == "json":
        print(json.dumps({
            "stage": "python",
            "python_code": py_code,
            "errors": [],
            "error_count": 0,
        }, ensure_ascii=False, indent=2))
    elif not output_file:
        print(py_code, end="")

    return 0


def main() -> None:
    arg_parser = argparse.ArgumentParser(
        description="Транслятор Java в Python (Этапы 1–5: Lexer → Parser → Semantic → IR → Python)"
    )
    arg_parser.add_argument("code", nargs="?", help="Исходный код Java")
    arg_parser.add_argument("-f", "--file", metavar="FILE", help="Путь к .java файлу")
    arg_parser.add_argument("-o", "--output", metavar="FILE", help="Сохранить сгенерированный .py код в файл")
    arg_parser.add_argument(
        "--stage",
        choices=["lex", "parse", "semantic", "ir", "python"],
        default="python",
        help="Этап трансляции (по умолчанию: python)",
    )
    arg_parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Формат вывода (по умолчанию: text)",
    )
    arg_parser.add_argument(
        "--errors-only",
        action="store_true",
        help="Вывести только список ошибок",
    )

    args = arg_parser.parse_args()
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            source = f.read()
    elif args.code:
        source = args.code
    elif not sys.stdin.isatty():
        source = sys.stdin.read()
    else:
        arg_parser.print_help()
        sys.exit(1)

    sys.exit(run_pipeline(source, args.stage, args.format, args.errors_only, args.output))


if __name__ == "__main__":
    main()
