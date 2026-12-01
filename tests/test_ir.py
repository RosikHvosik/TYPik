"""
Модульные тесты для генератора промежуточного представления (IRGenerator) — Этап 4.
"""

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.ir_generator import IRGenerator
from src.ir_nodes import (
    IRAssign,
    IRBinaryOp,
    IRCall,
    IRCast,
    IRConst,
    IRExprStmt,
    IRFieldAccess,
    IRForEach,
    IRReturn,
    IRThis,
    IRVar,
    IRVarDecl,
    IRWhile,
    format_ir,
    ir_to_dict,
)


def build_ir(source: str):
    tokens = Lexer(source).tokenize()
    ast = Parser(tokens).parse()
    sem = SemanticAnalyzer().analyze(ast)
    ir = IRGenerator(sem).generate()
    return ir, sem


class TestIRGeneratorLowering(unittest.TestCase):
    """Тесты понижения AST в IR."""

    def test_entry_class_and_implicit_this_resolution(self):
        code = """
        package demo;
        public class Counter {
            private int count = 0;
            private static int total = 0;

            public void inc() {
                count++;
                total += 1;
            }

            public int getCount() {
                return count;
            }

            public static void main(String[] args) {
                Counter c = new Counter();
                c.inc();
                System.out.println(c.getCount());
            }
        }
        """
        ir, sem = build_ir(code)
        self.assertFalse(sem.has_errors(), sem.errors)
        self.assertEqual(ir.package_name, "demo")
        self.assertEqual(ir.entry_class, "Counter")

        cls = ir.classes[0]
        inc_method = next(m for m in cls.methods if m.name == "inc")
        # count++ -> this.count = this.count + 1
        assign1 = inc_method.body[0]
        self.assertIsInstance(assign1, IRAssign)
        self.assertIsInstance(assign1.target, IRFieldAccess)
        self.assertIsInstance(assign1.target.receiver, IRThis)
        self.assertFalse(assign1.target.is_static)

        # total += 1 -> Counter.total = Counter.total + 1
        assign2 = inc_method.body[1]
        self.assertIsInstance(assign2, IRAssign)
        self.assertIsInstance(assign2.target, IRFieldAccess)
        self.assertTrue(assign2.target.is_static)
        self.assertEqual(assign2.target.receiver.name, "Counter")

    def test_overload_resolution_and_mangling(self):
        code = """
        class Calc {
            public int add(int a, int b) {
                return a + b;
            }
            public double add(double a, double b) {
                return a + b;
            }
            public void demo() {
                int r1 = add(1, 2);
                double r2 = add(1.5, 2);
            }
        }
        """
        ir, sem = build_ir(code)
        self.assertFalse(sem.has_errors(), sem.errors)
        cls = ir.classes[0]
        ir_names = {m.ir_name for m in cls.methods}
        self.assertIn("add__int_int", ir_names)
        self.assertIn("add__double_double", ir_names)

        demo = next(m for m in cls.methods if m.name == "demo")
        call1 = demo.body[0].initializer
        call2 = demo.body[1].initializer
        self.assertIsInstance(call1, IRCall)
        self.assertIsInstance(call2, IRCall)
        self.assertEqual(call1.resolved_ir_name, "add__int_int")
        self.assertEqual(call2.resolved_ir_name, "add__double_double")

    def test_postfix_and_prefix_increment_lowering(self):
        code = """
        class IncTest {
            void test() {
                int i = 0;
                int a = i++;
                int b = ++i;
            }
        }
        """
        ir, sem = build_ir(code)
        self.assertFalse(sem.has_errors(), sem.errors)
        body = ir.classes[0].methods[0].body
        # i = 0; _t0 = i; i = i + 1; a = _t0; i = i + 1; b = i
        self.assertIsInstance(body[0], IRVarDecl)  # i = 0
        self.assertIsInstance(body[1], IRVarDecl)  # _t0 = i
        self.assertEqual(body[1].name, "_t0")
        self.assertIsInstance(body[2], IRAssign)   # i = i + 1
        self.assertIsInstance(body[3], IRVarDecl)  # a = _t0
        self.assertEqual(body[3].initializer.name, "_t0")
        self.assertIsInstance(body[4], IRAssign)   # i = i + 1
        self.assertIsInstance(body[5], IRVarDecl)  # b = i
        self.assertEqual(body[5].initializer.name, "i")

    def test_string_concat_and_integer_division_flags(self):
        code = """
        class Ops {
            void test() {
                int q = 7 / 2;
                double d = 7.0 / 2;
                String s = "val=" + q;
            }
        }
        """
        ir, sem = build_ir(code)
        self.assertFalse(sem.has_errors(), sem.errors)
        body = ir.classes[0].methods[0].body

        int_div_expr = body[0].initializer
        self.assertIsInstance(int_div_expr, IRBinaryOp)
        self.assertTrue(int_div_expr.is_int_div)

        float_div_expr = body[1].initializer
        self.assertIsInstance(float_div_expr, IRBinaryOp)
        self.assertFalse(float_div_expr.is_int_div)

        concat_expr = body[2].initializer
        self.assertIsInstance(concat_expr, IRBinaryOp)
        self.assertTrue(concat_expr.is_string_concat)
        self.assertIsInstance(concat_expr.right, IRCast)
        self.assertEqual(concat_expr.right.target_type, "String")

    def test_for_loop_normalized_to_while_and_serialization(self):
        code = """
        class Loop {
            int sum(int[] arr) {
                int s = 0;
                for (int i = 0; i < arr.length; i++) {
                    s += arr[i];
                }
                for (int x : arr) {
                    s += x;
                }
                return s;
            }
        }
        """
        ir, sem = build_ir(code)
        self.assertFalse(sem.has_errors(), sem.errors)
        body = ir.classes[0].methods[0].body
        self.assertIsInstance(body[1], IRVarDecl)  # int i = 0
        self.assertIsInstance(body[2], IRWhile)    # while (i < arr.length) with post_body
        self.assertEqual(len(body[2].post_body), 1)
        self.assertIsInstance(body[3], IRForEach)
        self.assertIsInstance(body[4], IRReturn)

        txt = format_ir(ir)
        self.assertIn("class Loop:", txt)
        self.assertIn("foreach x: int in arr:", txt)
        d = ir_to_dict(ir)
        self.assertEqual(d["ir"], "IRProgram")


if __name__ == "__main__":
    unittest.main()
