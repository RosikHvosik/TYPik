"""
Модульные и runtime-тесты для генератора кода Python (PythonCodeGenerator) — Этап 5.

Каждый тест не только проверяет корректность генерации, но и реально
исполняет сгенерированный Python-код, сравнивая результат с поведением Java.
"""

import contextlib
import io
import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.ir_generator import IRGenerator
from src.codegen import PythonCodeGenerator


def translate_and_run(java_source: str):
    """Прогнать Java-код через все 5 этапов и выполнить полученный Python-код."""
    lexer = Lexer(java_source)
    tokens = lexer.tokenize()
    assert not lexer.has_errors(), lexer.get_errors()

    parser = Parser(tokens)
    ast = parser.parse()
    assert not parser.has_errors(), parser.get_errors()

    sem = SemanticAnalyzer().analyze(ast)
    assert not sem.has_errors(), sem.errors

    ir = IRGenerator(sem).generate()
    py_code = PythonCodeGenerator(ir).generate()

    stdout_buf = io.StringIO()
    ns = {"__name__": "__main__"}
    with contextlib.redirect_stdout(stdout_buf):
        exec(compile(py_code, "<translated>", "exec"), ns)
    return py_code, stdout_buf.getvalue().splitlines()


class TestCodegenExecution(unittest.TestCase):
    """Тесты генерации и исполнения транслированных программ."""

    def test_oop_inheritance_enum_and_static_init(self):
        code = """
        enum Role { ADMIN, USER }

        class Person {
            protected String name;
            public Person(String name) {
                this.name = name;
            }
            public String greet() {
                return "Hi, " + this.name;
            }
        }

        class Employee extends Person {
            private static int count = 0;
            private Role role;

            static {
                count = 10;
            }

            public Employee(String name, Role role) {
                super(name);
                this.role = role;
                count++;
            }

            @Override
            public String greet() {
                return super.greet() + " [" + this.role + "]";
            }

            public static void main(String[] args) {
                Employee e = new Employee("Bob", Role.ADMIN);
                System.out.println(e.greet());
                System.out.println("count=" + count);
            }
        }
        """
        _, lines = translate_and_run(code)
        self.assertEqual(lines, ["Hi, Bob [Role.ADMIN]", "count=11"])

    def test_overloaded_methods_and_constructors(self):
        code = """
        public class OverloadDemo {
            private int val;

            public OverloadDemo() {
                this.val = 0;
            }

            public OverloadDemo(int v) {
                this.val = v;
            }

            public int add(int a, int b) {
                return a + b + val;
            }

            public double add(double a, double b) {
                return a + b + val;
            }

            public static void main(String[] args) {
                OverloadDemo d0 = new OverloadDemo();
                OverloadDemo d1 = new OverloadDemo(10);
                System.out.println(d0.add(2, 3));
                System.out.println(d1.add(2.5, 3.5));
            }
        }
        """
        _, lines = translate_and_run(code)
        self.assertEqual(lines, ["5", "16.0"])

    def test_for_continue_dowhile_and_switch(self):
        code = """
        public class ControlDemo {
            public static void main(String[] args) {
                int sum = 0;
                for (int i = 0; i < 6; i++) {
                    if (i % 2 == 0) {
                        continue;
                    }
                    sum += i;
                }
                System.out.println("sum=" + sum);

                int k = 0;
                do {
                    k++;
                    if (k == 2) continue;
                    System.out.println("k=" + k);
                } while (k < 3);

                int code = 2;
                switch (code) {
                    case 1:
                    case 2:
                        System.out.println("one-or-two");
                        break;
                    default:
                        System.out.println("other");
                }
            }
        }
        """
        _, lines = translate_and_run(code)
        self.assertEqual(lines, ["sum=9", "k=1", "k=3", "one-or-two"])

    def test_switch_fallthrough_and_exceptions(self):
        code = """
        public class FallAndTry {
            public static void main(String[] args) {
                int x = 1;
                switch (x) {
                    case 1:
                        System.out.println("c1");
                    case 2:
                        System.out.println("c2");
                        break;
                    default:
                        System.out.println("def");
                }

                try {
                    throw new RuntimeException("boom");
                } catch (RuntimeException e) {
                    System.out.println("caught:" + e.getMessage());
                } finally {
                    System.out.println("done");
                }
            }
        }
        """
        _, lines = translate_and_run(code)
        self.assertEqual(lines, ["c1", "c2", "caught:boom", "done"])

    def test_java_int_division_postfix_string_math_and_arrays(self):
        code = """
        public class MathStringDemo {
            public static void main(String[] args) {
                int a = 7 / 2;
                int b = -7 / 2;
                double c = 7.0 / 2;
                int i = 5;
                int post = i++;
                int pre = ++i;
                System.out.println(a + "," + b + "," + c + "," + post + "," + pre);

                String s = "  Hello Java  ".trim().toUpperCase();
                System.out.println(s.substring(0, 5) + ":" + s.contains("JAVA") + ":" + s.length());

                int[] arr = new int[3];
                arr[1] = 42;
                System.out.println(arr.length + ":" + arr[1] + ":" + (int) Math.sqrt(16));
            }
        }
        """
        _, lines = translate_and_run(code)
        self.assertEqual(lines, [
            "3,-3,3.5,5,7",
            "HELLO:True:10",
            "3:42:4",
        ])


if __name__ == "__main__":
    unittest.main()
