"""
Модульные тесты для семантического анализатора (SemanticAnalyzer) — Этап 3.
"""

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer, TypeInfo


def analyze_source(source: str):
    tokens = Lexer(source).tokenize()
    program = Parser(tokens).parse()
    analyzer = SemanticAnalyzer()
    result = analyzer.analyze(program)
    return result, program


class TestSemanticValidPrograms(unittest.TestCase):
    """Тесты корректных программ: таблица символов, типы, наследование, перегрузка."""

    def test_valid_class_types_and_resolved_types(self):
        code = """
        public class Calculator {
            private final int base = 10;

            public int add(int a, int b) {
                int sum = a + b + base;
                return sum;
            }

            public double add(double a, double b) {
                return a + b;
            }

            public static void main(String[] args) {
                Calculator calc = new Calculator();
                int r1 = calc.add(2, 3);
                double r2 = calc.add(2.5, 3);
                String msg = "Result: " + r1 + ", " + r2;
                System.out.println(msg);
            }
        }
        """
        result, program = analyze_source(code)
        self.assertFalse(result.has_errors(), result.errors)

        cls_info = result.classes["Calculator"]
        self.assertIn("base", cls_info.fields)
        self.assertEqual(len(cls_info.methods["add"]), 2)

        # Проверяем, что resolved_type проставлен на AST-выражениях
        main_method = cls_info  # проверка структуры AST
        main_ast = program.declarations[0].members[3]
        msg_init = main_ast.body.statements[3].declarators[0].initializer
        self.assertEqual(msg_init.resolved_type, TypeInfo("String"))

    def test_inheritance_and_polymorphism(self):
        code = """
        class Animal {
            protected String name;
            public Animal(String name) {
                this.name = name;
            }
            public String speak() {
                return "...";
            }
        }

        class Dog extends Animal implements Runnable {
            public Dog(String name) {
                super();
            }
            @Override
            public void run() {
                System.out.println(this.name);
            }
        }

        class Main {
            void test() {
                Animal a = new Dog("Rex");
                String s = a.speak();
                Runnable r = new Dog("Buddy");
                r.run();
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertFalse(result.has_errors(), result.errors)

    def test_arrays_loops_and_widening(self):
        code = """
        class ArraysDemo {
            double sum(int[] nums) {
                double total = 0;
                for (int i = 0; i < nums.length; i++) {
                    total += nums[i];
                }
                for (int x : nums) {
                    total += x;
                }
                return total;
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertFalse(result.has_errors(), result.errors)


class TestSemanticErrors(unittest.TestCase):
    """Тесты обнаружения семантических ошибок."""

    def test_undeclared_variable_and_type_mismatch(self):
        code = """
        class Bad {
            void test() {
                int x = "hello";
                y = 5;
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertTrue(any("Incompatible types" in e for e in result.errors))
        self.assertTrue(any("Undeclared identifier 'y'" in e for e in result.errors))

    def test_duplicate_declarations(self):
        code = """
        class Dup {
            int x;
            int x;
            void f(int a) {
                int a = 1;
                int b = 2;
                int b = 3;
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertTrue(any("Duplicate field 'x'" in e for e in result.errors))
        self.assertTrue(any("Duplicate local variable 'a'" in e for e in result.errors))
        self.assertTrue(any("Duplicate local variable 'b'" in e for e in result.errors))

    def test_final_reassignment_error(self):
        code = """
        class ConstTest {
            void test() {
                final int x = 10;
                x = 20;
                x++;
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertGreaterEqual(len(result.errors), 2)
        self.assertTrue(any("final variable 'x'" in e for e in result.errors))

    def test_return_type_and_missing_return_path(self):
        code = """
        class RetTest {
            int maybe(boolean flag) {
                if (flag) {
                    return 1;
                }
            }
            void wrongVoid() {
                return 42;
            }
            int wrongType() {
                return "no";
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertTrue(any("Missing return statement" in e for e in result.errors))
        self.assertTrue(any("void method" in e for e in result.errors))
        self.assertTrue(any("Incompatible types in return value" in e for e in result.errors))

    def test_break_continue_and_conditions(self):
        code = """
        class ControlErr {
            void test() {
                break;
                continue;
                if (123) {
                    return;
                }
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertTrue(any("'break' outside" in e for e in result.errors))
        self.assertTrue(any("'continue' outside" in e for e in result.errors))
        self.assertTrue(any("Expected boolean in if condition" in e for e in result.errors))

    def test_static_context_and_cyclic_inheritance(self):
        code = """
        class A extends B {}
        class B extends A {}

        class StaticErr {
            int instanceField = 5;
            void instanceMethod() {}

            static void badStatic() {
                int x = instanceField;
                instanceMethod();
                Object self = this;
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertTrue(any("Cyclic inheritance" in e for e in result.errors))
        self.assertTrue(any("non-static field 'instanceField'" in e for e in result.errors))
        self.assertTrue(any("non-static method 'instanceMethod'" in e for e in result.errors))
        self.assertTrue(any("'this' in a static context" in e for e in result.errors))

    def test_method_overload_and_constructor_mismatch(self):
        code = """
        class Box {
            public Box(int size) {}
            void put(String s) {}
        }
        class User {
            void run() {
                Box b1 = new Box();
                Box b2 = new Box(10);
                b2.put(123);
            }
        }
        """
        result, _ = analyze_source(code)
        self.assertTrue(result.has_errors())
        self.assertTrue(any("constructor 'Box'" in e for e in result.errors))
        self.assertTrue(any("method 'Box.put'" in e for e in result.errors))


if __name__ == "__main__":
    unittest.main()
