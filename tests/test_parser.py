"""
Модульные тесты для синтаксического анализатора (Parser) и AST — Этап 2.
"""

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.ast_nodes import (
    AssignExpr,
    BinaryExpr,
    BreakStmt,
    CallExpr,
    CastExpr,
    ClassDecl,
    ContinueStmt,
    DoWhileStmt,
    FieldDecl,
    ForEachStmt,
    ForStmt,
    IdentifierExpr,
    IfStmt,
    IndexAccessExpr,
    InstanceOfExpr,
    LiteralExpr,
    MemberAccessExpr,
    MethodDecl,
    NewArrayExpr,
    NewObjectExpr,
    ReturnStmt,
    SwitchStmt,
    TernaryExpr,
    TryStmt,
    UnaryExpr,
    VarDeclStmt,
    WhileStmt,
    ast_to_dict,
    format_ast,
)


def parse_source(source: str):
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse()
    return program, parser, lexer


class TestParserDeclarations(unittest.TestCase):
    """Тесты разбора package, import, классов, интерфейсов, enum и членов."""

    def test_package_imports_and_class(self):
        code = """
        package com.example.app;
        import java.util.*;
        import static java.lang.Math.PI;

        public class Sample extends Base implements Runnable {
            private static final int MAX = 100;
            private String name;

            public Sample(String name) {
                this.name = name;
            }

            @Override
            public void run() {
                System.out.println(this.name);
            }
        }
        """
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors(), parser.get_errors())
        self.assertEqual(program.package_decl.name, "com.example.app")
        self.assertEqual(len(program.imports), 2)
        self.assertTrue(program.imports[0].is_wildcard)
        self.assertTrue(program.imports[1].is_static)

        cls = program.declarations[0]
        self.assertIsInstance(cls, ClassDecl)
        self.assertEqual(cls.name, "Sample")
        self.assertEqual(cls.superclass.name, "Base")
        self.assertEqual([i.name for i in cls.interfaces], ["Runnable"])
        self.assertEqual(len(cls.members), 4)
        self.assertIsInstance(cls.members[0], FieldDecl)
        self.assertIsInstance(cls.members[1], FieldDecl)
        self.assertTrue(cls.members[2].is_constructor)
        self.assertIsInstance(cls.members[3], MethodDecl)
        self.assertEqual(cls.members[3].annotations[0].name, "Override")

    def test_interface_enum_and_nested_class(self):
        code = """
        public interface Greeter {
            String greet(String name);
        }

        public class Outer {
            private enum Status { ACTIVE, INACTIVE }
            public static class Inner {
                int value = 1;
            }
        }
        """
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors(), parser.get_errors())
        self.assertEqual(program.declarations[0].kind, "interface")
        self.assertIsNone(program.declarations[0].members[0].body)

        outer = program.declarations[1]
        self.assertEqual(outer.members[0].kind, "enum")
        self.assertEqual([c.name for c in outer.members[0].enum_constants], ["ACTIVE", "INACTIVE"])
        self.assertEqual(outer.members[1].name, "Inner")

    def test_nested_generics_splitting_right_angle(self):
        code = """
        class Box {
            List<List<String>> matrix = new ArrayList<>();
        }
        """
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors(), parser.get_errors())
        field = program.declarations[0].members[0]
        self.assertEqual(field.var_type.format_type(), "List<List<String>>")


class TestParserExpressions(unittest.TestCase):
    """Тесты приоритетов операторов и разбора выражений."""

    def _parse_expr(self, expr_src: str):
        code = f"class T {{ void m() {{ var_x = {expr_src}; }} }}"
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors(), parser.get_errors())
        stmt = program.declarations[0].members[0].body.statements[0]
        return stmt.expression.value

    def test_operator_precedence(self):
        expr = self._parse_expr("1 + 2 * 3 - 4 / 2")
        # ((1 + (2 * 3)) - (4 / 2))
        self.assertIsInstance(expr, BinaryExpr)
        self.assertEqual(expr.operator, "-")
        self.assertEqual(expr.left.operator, "+")
        self.assertEqual(expr.left.right.operator, "*")
        self.assertEqual(expr.right.operator, "/")

    def test_assignment_and_ternary_right_associative(self):
        expr = self._parse_expr("a ? b : c ? d : e")
        self.assertIsInstance(expr, TernaryExpr)
        self.assertIsInstance(expr.else_expr, TernaryExpr)

        code = "class T { void m() { int a; int b; a = b += 5; } }"
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors(), parser.get_errors())
        assign = program.declarations[0].members[0].body.statements[2].expression
        self.assertIsInstance(assign, AssignExpr)
        self.assertIsInstance(assign.value, AssignExpr)
        self.assertEqual(assign.value.operator, "+=")

    def test_cast_vs_parenthesized_subtraction(self):
        cast_expr = self._parse_expr("(int) 3.14")
        self.assertIsInstance(cast_expr, CastExpr)
        self.assertEqual(cast_expr.target_type.name, "int")

        sub_expr = self._parse_expr("(a) - b")
        self.assertIsInstance(sub_expr, BinaryExpr)
        self.assertEqual(sub_expr.operator, "-")

    def test_postfix_calls_arrays_new_and_instanceof(self):
        expr = self._parse_expr("arr[0].foo(1, 2).bar++")
        self.assertIsInstance(expr, UnaryExpr)
        self.assertTrue(expr.is_postfix)
        self.assertIsInstance(expr.operand, MemberAccessExpr)
        self.assertIsInstance(expr.operand.obj, CallExpr)
        self.assertIsInstance(expr.operand.obj.callee.obj, IndexAccessExpr)

        new_arr = self._parse_expr("new int[]{1, 2, 3}")
        self.assertIsInstance(new_arr, NewArrayExpr)
        self.assertEqual(len(new_arr.initializer.elements), 3)

        new_obj = self._parse_expr('new String("abc")')
        self.assertIsInstance(new_obj, NewObjectExpr)
        self.assertEqual(new_obj.type_ref.name, "String")

        inst = self._parse_expr("x instanceof String")
        self.assertIsInstance(inst, InstanceOfExpr)
        self.assertEqual(inst.target_type.name, "String")


class TestParserStatements(unittest.TestCase):
    """Тесты разбора управляющих конструкций."""

    def test_control_flow_statements(self):
        code = """
        class Flow {
            int test(int n, int[] arr) {
                int sum = 0;
                if (n > 0) {
                    sum += n;
                } else {
                    return 0;
                }
                for (int i = 0; i < n; i++) {
                    if (i == 2) continue;
                    sum += i;
                }
                for (int item : arr) {
                    sum += item;
                }
                while (sum > 100) {
                    sum--;
                    break;
                }
                do {
                    sum++;
                } while (sum < 0);

                switch (n) {
                    case 1:
                    case 2:
                        sum += 10;
                        break;
                    default:
                        sum += 1;
                }

                try {
                    if (sum < 0) throw new RuntimeException("neg");
                } catch (RuntimeException | Exception e) {
                    sum = 0;
                } finally {
                    sum++;
                }
                return sum;
            }
        }
        """
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors(), parser.get_errors())
        stmts = program.declarations[0].members[0].body.statements
        self.assertIsInstance(stmts[0], VarDeclStmt)
        self.assertIsInstance(stmts[1], IfStmt)
        self.assertIsInstance(stmts[2], ForStmt)
        self.assertIsInstance(stmts[3], ForEachStmt)
        self.assertIsInstance(stmts[4], WhileStmt)
        self.assertIsInstance(stmts[5], DoWhileStmt)
        self.assertIsInstance(stmts[6], SwitchStmt)
        self.assertEqual(len(stmts[6].cases), 2)
        self.assertIsInstance(stmts[7], TryStmt)
        self.assertEqual(len(stmts[7].catches[0].exception_types), 2)
        self.assertIsInstance(stmts[8], ReturnStmt)


class TestParserErrorsAndFormatting(unittest.TestCase):
    """Тесты восстановления после синтаксических ошибок и сериализации AST."""

    def test_error_recovery_collects_multiple_errors(self):
        code = """
        class Broken {
            void a() {
                int x = ;
                int y = 10;
            }
            void b() {
                if (true {
                    return;
                }
            }
        }
        """
        program, parser, _ = parse_source(code)
        self.assertTrue(parser.has_errors())
        self.assertGreaterEqual(len(parser.get_errors()), 2)
        self.assertTrue(all(e.startswith("Syntax error at ") for e in parser.get_errors()))
        self.assertEqual(len(program.declarations), 1)
        self.assertEqual(len(program.declarations[0].members), 2)

    def test_ast_to_dict_and_format_ast(self):
        code = "class A { int x = 1 + 2; }"
        program, parser, _ = parse_source(code)
        self.assertFalse(parser.has_errors())
        d = ast_to_dict(program)
        self.assertEqual(d["node"], "Program")
        self.assertEqual(d["declarations"][0]["name"], "A")
        txt = format_ast(program)
        self.assertIn("Program", txt)
        self.assertIn("BinaryExpr", txt)


if __name__ == "__main__":
    unittest.main()
