"""
Сквозные интеграционные тесты полного 5-этапного конвейера:
Lexer -> Parser -> SemanticAnalyzer -> IRGenerator -> PythonCodeGenerator.
"""

import contextlib
import io
import os
import unittest
from src.codegen import PythonCodeGenerator
from src.ir_generator import IRGenerator
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer


class TestPipelineIntegration(unittest.TestCase):
    """Интеграционные тесты полного конвейера транслятора (этапы 1-5)."""

    def test_sample_java_file_passes_all_five_stages_and_executes(self):
        sample_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "examples", "sample.java"
        )
        with open(sample_path, "r", encoding="utf-8") as f:
            source = f.read()

        lexer = Lexer(source)
        tokens = lexer.tokenize()
        self.assertFalse(lexer.has_errors(), lexer.get_errors())

        parser = Parser(tokens)
        ast = parser.parse()
        self.assertFalse(parser.has_errors(), parser.get_errors())

        analyzer = SemanticAnalyzer()
        sem_result = analyzer.analyze(ast)
        self.assertFalse(sem_result.has_errors(), sem_result.errors)

        summary = sem_result.to_dict()
        self.assertIn("OrderProcessor", summary["classes"])
        self.assertEqual(summary["error_count"], 0)

        ir_program = IRGenerator(sem_result).generate()
        self.assertEqual(ir_program.entry_class, "OrderProcessor")
        self.assertEqual(len(ir_program.classes), 1)
        self.assertEqual(ir_program.classes[0].name, "OrderProcessor")

        py_code = PythonCodeGenerator(ir_program).generate()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(compile(py_code, "sample.py", "exec"), {"__name__": "__main__"})
        output_lines = buf.getvalue().splitlines()
        self.assertEqual(len(output_lines), 2)
        self.assertTrue(output_lines[0].startswith("Alice [VIP]: "))
        self.assertAlmostEqual(float(output_lines[0].split(": ")[1]), 148.8, places=9)
        self.assertEqual(output_lines[1], "Notes count: 1")

    def test_errors_java_file_reports_lexical_errors_gracefully(self):
        errors_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "examples", "errors.java"
        )
        with open(errors_path, "r", encoding="utf-8") as f:
            source = f.read()

        lexer = Lexer(source)
        tokens = lexer.tokenize()
        self.assertTrue(lexer.has_errors())

        # Парсер и семантический анализатор не падают даже на ошибочных токенах
        parser = Parser(tokens)
        ast = parser.parse()
        sem = SemanticAnalyzer().analyze(ast)
        self.assertIsNotNone(ast)
        self.assertIsNotNone(sem)


if __name__ == "__main__":
    unittest.main()
