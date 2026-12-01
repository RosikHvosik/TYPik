"""
Генератор целевого кода Python (Code Generator) — Этап 5 транслятора.

Преобразует промежуточное представление IRProgram (Этап 4)
в чистый, исполняемый исходный код на языке Python 3.
"""

from typing import List, Optional, Set
from src.ir_nodes import (
    IRArrayAccess,
    IRArrayLiteral,
    IRAssert,
    IRAssign,
    IRBinaryOp,
    IRBreak,
    IRCall,
    IRCast,
    IRClass,
    IRConst,
    IRContinue,
    IRDoWhile,
    IRExpr,
    IRExprStmt,
    IRField,
    IRFieldAccess,
    IRForEach,
    IRIf,
    IRInstanceOf,
    IRMethod,
    IRNewArray,
    IRNewObject,
    IRProgram,
    IRReturn,
    IRStmt,
    IRSuper,
    IRSwitch,
    IRTemp,
    IRTernary,
    IRThis,
    IRThrow,
    IRTry,
    IRUnaryOp,
    IRVar,
    IRVarDecl,
    IRWhile,
)


_DEFAULT_VALUES = {
    "int": "0",
    "long": "0",
    "short": "0",
    "byte": "0",
    "float": "0.0",
    "double": "0.0",
    "boolean": "False",
    "char": "''",
    "String": "None",
}

_EXCEPTION_MAP = {
    "RuntimeException": "RuntimeError",
    "Exception": "Exception",
    "Throwable": "Exception",
    "IllegalArgumentException": "ValueError",
    "IndexOutOfBoundsException": "IndexError",
    "NullPointerException": "AttributeError",
}

_TYPE_MAP = {
    "String": "str",
    "Object": "object",
    "int": "int",
    "long": "int",
    "short": "int",
    "byte": "int",
    "float": "float",
    "double": "float",
    "boolean": "bool",
    "List": "list",
    "ArrayList": "list",
    **_EXCEPTION_MAP,
}


class PythonCodeGenerator:
    """Генератор исполняемого Python-кода из IRProgram."""

    def __init__(self, ir_program: IRProgram):
        self.program = ir_program
        self._imports: Set[str] = set()
        self._do_counter: int = 0
        self._switch_counter: int = 0

    def generate(self) -> str:
        """Сгенерировать полный текст Python-модуля."""
        self._imports = set()
        self._do_counter = 0
        self._switch_counter = 0

        body_lines: List[str] = []
        if self.program.package_name:
            body_lines.append(f"# Java package: {self.program.package_name}")

        for cls in self.program.classes:
            if body_lines:
                body_lines.append("")
            body_lines.extend(self._emit_class(cls, indent=0))

        if self.program.entry_class:
            self._imports.add("import sys")
            body_lines.extend([
                "",
                'if __name__ == "__main__":',
                f"    {self.program.entry_class}.main(sys.argv[1:])",
            ])

        header: List[str] = []
        for imp in sorted(self._imports):
            header.append(imp)
        if header:
            header.append("")

        return "\n".join(header + body_lines).rstrip() + "\n"

    # =========================================================================
    # Классы, поля, конструкторы, методы
    # =========================================================================

    def _emit_class(self, cls: IRClass, indent: int) -> List[str]:
        pad = "    " * indent
        lines: List[str] = []

        if cls.kind == "enum":
            self._imports.add("from enum import Enum")
            lines.append(f"{pad}class {cls.name}(Enum):")
            if cls.enum_constants:
                for const_name in cls.enum_constants:
                    lines.append(f'{pad}    {const_name} = "{const_name}"')
            elif not cls.fields and not cls.methods and not cls.nested_classes:
                lines.append(f"{pad}    pass")
            for nested in cls.nested_classes:
                lines.extend(self._emit_class(nested, indent + 1))
            for m in cls.methods:
                lines.append("")
                lines.extend(self._emit_method(m, [], indent + 1))
            return lines

        bases: List[str] = []
        if cls.superclass and cls.superclass != "Object":
            bases.append(cls.superclass)
        for iface in cls.interfaces:
            if iface not in ("Runnable",):
                bases.append(iface)
        base_clause = f"({', '.join(bases)})" if bases else ""
        lines.append(f"{pad}class {cls.name}{base_clause}:")

        static_fields = [f for f in cls.fields if f.is_static]
        instance_fields = [f for f in cls.fields if not f.is_static]
        constructors = [m for m in cls.methods if m.is_constructor]
        regular_methods = [m for m in cls.methods if not m.is_constructor]

        has_body = False
        deferred_static_inits: List[str] = []
        for sf in static_fields:
            has_body = True
            if sf.initializer is None or isinstance(sf.initializer, (IRConst, IRArrayLiteral)):
                val = self._emit_expr(sf.initializer) if sf.initializer else self._default_for(sf.field_type)
                lines.append(f"{pad}    {sf.name} = {val}")
            else:
                lines.append(f"{pad}    {sf.name} = {self._default_for(sf.field_type)}")
                deferred_static_inits.append(f"{pad}{cls.name}.{sf.name} = {self._emit_expr(sf.initializer)}")

        for nested in cls.nested_classes:
            has_body = True
            lines.append("")
            lines.extend(self._emit_class(nested, indent + 1))

        # Конструкторы
        if len(constructors) > 1:
            has_body = True
            lines.extend(self._emit_overloaded_constructors(constructors, instance_fields, indent + 1))
        elif len(constructors) == 1:
            has_body = True
            lines.append("")
            lines.extend(self._emit_method(constructors[0], instance_fields, indent + 1))
        elif instance_fields:
            has_body = True
            lines.append("")
            lines.append(f"{pad}    def __init__(self):")
            for f in instance_fields:
                val = self._emit_expr(f.initializer) if f.initializer else self._default_for(f.field_type)
                lines.append(f"{pad}        self.{f.name} = {val}")

        for m in regular_methods:
            has_body = True
            lines.append("")
            lines.extend(self._emit_method(m, [], indent + 1))

        if not has_body:
            lines.append(f"{pad}    pass")

        # Отложенная инициализация статических полей и static { ... } после определения класса
        if deferred_static_inits or cls.static_init:
            lines.append("")
            lines.extend(deferred_static_inits)
            lines.extend(self._emit_stmts(cls.static_init, indent))

        return lines

    def _emit_overloaded_constructors(
        self,
        constructors: List[IRMethod],
        instance_fields: List[IRField],
        indent: int,
    ) -> List[str]:
        pad = "    " * indent
        lines: List[str] = [""]
        for idx, ctor in enumerate(constructors):
            helper = IRMethod(
                name=ctor.name,
                ir_name=f"_ctor_{idx}",
                params=ctor.params,
                return_type="void",
                is_static=False,
                is_constructor=True,
                body=ctor.body,
            )
            lines.extend(self._emit_method(helper, instance_fields, indent))
            lines.append("")

        lines.append(f"{pad}def __init__(self, *args):")
        for idx, ctor in enumerate(constructors):
            kw = "if" if idx == 0 else "elif"
            checks = [f"len(args) == {len(ctor.params)}"]
            for p_idx, p in enumerate(ctor.params):
                py_t = self._map_type_for_isinstance(p.param_type)
                if py_t:
                    checks.append(f"isinstance(args[{p_idx}], {py_t})")
            lines.append(f"{pad}    {kw} {' and '.join(checks)}:")
            lines.append(f"{pad}        self._ctor_{idx}(*args)")
        lines.append(f"{pad}    else:")
        lines.append(f'{pad}        raise TypeError("No matching constructor overload")')
        return lines

    def _emit_method(
        self,
        method: IRMethod,
        instance_fields: List[IRField],
        indent: int,
    ) -> List[str]:
        pad = "    " * indent
        lines: List[str] = []
        param_names = [p.name for p in method.params]
        if method.params and method.params[-1].is_varargs:
            param_names[-1] = "*" + param_names[-1]

        if method.is_static:
            lines.append(f"{pad}@staticmethod")
            sig = ", ".join(param_names)
        else:
            sig = ", ".join(["self"] + param_names)

        lines.append(f"{pad}def {method.ir_name}({sig}):")

        if method.is_abstract:
            lines.append(f"{pad}    raise NotImplementedError()")
            return lines

        body_lines: List[str] = []
        if method.is_constructor and instance_fields:
            for f in instance_fields:
                val = self._emit_expr(f.initializer) if f.initializer else self._default_for(f.field_type)
                body_lines.append(f"{pad}    self.{f.name} = {val}")

        body_lines.extend(self._emit_stmts(method.body, indent + 1))
        if not body_lines:
            body_lines.append(f"{pad}    pass")
        lines.extend(body_lines)
        return lines

    # =========================================================================
    # Инструкции
    # =========================================================================

    def _emit_stmts(self, stmts: List[IRStmt], indent: int) -> List[str]:
        lines: List[str] = []
        for s in stmts:
            lines.extend(self._emit_stmt(s, indent))
        return lines

    def _emit_block_or_pass(self, stmts: List[IRStmt], indent: int) -> List[str]:
        lines = self._emit_stmts(stmts, indent)
        if not lines:
            return ["    " * indent + "pass"]
        return lines

    def _emit_stmt(self, stmt: IRStmt, indent: int) -> List[str]:
        pad = "    " * indent

        if isinstance(stmt, IRVarDecl):
            val = self._emit_expr(stmt.initializer) if stmt.initializer else self._default_for(stmt.var_type)
            return [f"{pad}{stmt.name} = {val}"]

        if isinstance(stmt, IRAssign):
            return [f"{pad}{self._emit_expr(stmt.target)} = {self._emit_expr(stmt.value)}"]

        if isinstance(stmt, IRExprStmt):
            return [f"{pad}{self._emit_expr(stmt.expr)}"]

        if isinstance(stmt, IRReturn):
            if stmt.value is None:
                return [f"{pad}return"]
            return [f"{pad}return {self._emit_expr(stmt.value)}"]

        if isinstance(stmt, IRBreak):
            return [f"{pad}break"]

        if isinstance(stmt, IRContinue):
            return [f"{pad}continue"]

        if isinstance(stmt, IRThrow):
            return [f"{pad}raise {self._emit_expr(stmt.exception)}"]

        if isinstance(stmt, IRAssert):
            cond = self._emit_expr(stmt.condition)
            if stmt.message is not None:
                return [f"{pad}assert {cond}, {self._emit_expr(stmt.message)}"]
            return [f"{pad}assert {cond}"]

        if isinstance(stmt, IRIf):
            lines = [f"{pad}if {self._emit_expr(stmt.condition)}:"]
            lines.extend(self._emit_block_or_pass(stmt.then_body, indent + 1))
            if stmt.else_body:
                # Аккуратная свёртка else if -> elif
                if len(stmt.else_body) == 1 and isinstance(stmt.else_body[0], IRIf):
                    inner_lines = self._emit_stmt(stmt.else_body[0], indent)
                    inner_lines[0] = f"{pad}el" + inner_lines[0].lstrip()
                    lines.extend(inner_lines)
                else:
                    lines.append(f"{pad}else:")
                    lines.extend(self._emit_block_or_pass(stmt.else_body, indent + 1))
            return lines

        if isinstance(stmt, IRWhile):
            lines = [f"{pad}while {self._emit_expr(stmt.condition)}:"]
            if stmt.post_body:
                expanded = self._inject_post_before_continue(stmt.body, stmt.post_body)
                lines.extend(self._emit_stmts(expanded, indent + 1))
                lines.extend(self._emit_stmts(stmt.post_body, indent + 1))
            else:
                lines.extend(self._emit_block_or_pass(stmt.body, indent + 1))
            return lines

        if isinstance(stmt, IRDoWhile):
            flag = f"_do_{self._do_counter}"
            self._do_counter += 1
            lines = [
                f"{pad}{flag} = True",
                f"{pad}while {flag} or ({self._emit_expr(stmt.condition)}):",
                f"{pad}    {flag} = False",
            ]
            lines.extend(self._emit_stmts(stmt.body, indent + 1))
            return lines

        if isinstance(stmt, IRForEach):
            lines = [f"{pad}for {stmt.var_name} in {self._emit_expr(stmt.iterable)}:"]
            lines.extend(self._emit_block_or_pass(stmt.body, indent + 1))
            return lines

        if isinstance(stmt, IRSwitch):
            return self._emit_switch(stmt, indent)

        if isinstance(stmt, IRTry):
            lines = [f"{pad}try:"]
            lines.extend(self._emit_block_or_pass(stmt.try_body, indent + 1))
            for catch in stmt.catches:
                mapped = [self._map_exception(t) for t in catch.exception_types]
                exc_expr = mapped[0] if len(mapped) == 1 else f"({', '.join(mapped)})"
                lines.append(f"{pad}except {exc_expr} as {catch.var_name}:")
                lines.extend(self._emit_block_or_pass(catch.body, indent + 1))
            if stmt.finally_body:
                lines.append(f"{pad}finally:")
                lines.extend(self._emit_block_or_pass(stmt.finally_body, indent + 1))
            return lines

        return []

    def _inject_post_before_continue(
        self, stmts: List[IRStmt], post_body: List[IRStmt]
    ) -> List[IRStmt]:
        """Вставить post_body перед continue на текущем уровне цикла."""
        out: List[IRStmt] = []
        for s in stmts:
            if isinstance(s, IRContinue):
                out.extend(post_body)
                out.append(s)
            elif isinstance(s, IRIf):
                out.append(IRIf(
                    condition=s.condition,
                    then_body=self._inject_post_before_continue(s.then_body, post_body),
                    else_body=self._inject_post_before_continue(s.else_body, post_body),
                ))
            elif isinstance(s, IRTry):
                out.append(IRTry(
                    try_body=self._inject_post_before_continue(s.try_body, post_body),
                    catches=s.catches,
                    finally_body=self._inject_post_before_continue(s.finally_body, post_body),
                ))
            else:
                out.append(s)
        return out

    def _emit_switch(self, stmt: IRSwitch, indent: int) -> List[str]:
        pad = "    " * indent
        sw_var = f"_sw_{self._switch_counter}"
        self._switch_counter += 1
        lines = [f"{pad}{sw_var} = {self._emit_expr(stmt.expression)}"]

        # Проверяем, есть ли fall-through между ветками
        non_default_cases = [c for c in stmt.cases if None not in c.labels]
        default_cases = [c for c in stmt.cases if None in c.labels]

        has_fallthrough = False
        for idx, c in enumerate(stmt.cases[:-1]):
            if not c.body or not isinstance(c.body[-1], (IRBreak, IRReturn, IRThrow)):
                has_fallthrough = True
                break

        if not has_fallthrough:
            for idx, c in enumerate(non_default_cases):
                kw = "if" if idx == 0 else "elif"
                conds = " or ".join(f"{sw_var} == {self._emit_expr(lbl)}" for lbl in c.labels if lbl)
                lines.append(f"{pad}{kw} {conds}:")
                cleaned = c.body[:-1] if c.body and isinstance(c.body[-1], IRBreak) else c.body
                lines.extend(self._emit_block_or_pass(cleaned, indent + 1))
            if default_cases:
                c = default_cases[0]
                cleaned = c.body[:-1] if c.body and isinstance(c.body[-1], IRBreak) else c.body
                if non_default_cases:
                    lines.append(f"{pad}else:")
                    lines.extend(self._emit_block_or_pass(cleaned, indent + 1))
                else:
                    lines.extend(self._emit_stmts(cleaned, indent))
            return lines

        # Поддержка fall-through через цикл одного прохода
        matched_var = f"_sw_matched_{self._switch_counter}"
        lines.append(f"{pad}{matched_var} = False")
        lines.append(f"{pad}while True:")
        for c in stmt.cases:
            has_default = any(l is None for l in c.labels)
            if has_default:
                lines.append(f"{pad}    if True:")
            else:
                conds = " or ".join(f"{sw_var} == {self._emit_expr(lbl)}" for lbl in c.labels if lbl)
                lines.append(f"{pad}    if {matched_var} or ({conds}):")
                lines.append(f"{pad}        {matched_var} = True")
            lines.extend(self._emit_stmts(c.body, indent + 2))
        lines.append(f"{pad}    break")
        return lines

    # =========================================================================
    # Выражения и отображение встроенных API Java
    # =========================================================================

    def _emit_expr(self, expr: Optional[IRExpr]) -> str:
        if expr is None:
            return "None"

        if isinstance(expr, IRConst):
            if expr.ir_type == "null":
                return "None"
            if expr.ir_type == "boolean":
                return "True" if expr.value else "False"
            return repr(expr.value)

        if isinstance(expr, (IRVar, IRTemp)):
            return expr.name

        if isinstance(expr, IRThis):
            return "self"

        if isinstance(expr, IRSuper):
            return "super()"

        if isinstance(expr, IRUnaryOp):
            inner = self._emit_expr(expr.operand)
            if expr.op == "!":
                return f"(not {inner})"
            return f"({expr.op}{inner})"

        if isinstance(expr, IRBinaryOp):
            left = self._emit_expr(expr.left)
            right = self._emit_expr(expr.right)
            if expr.is_int_div:
                return f"int({left} / {right})"
            if expr.op == ">>>":
                return f"(({left} % 0x100000000) >> {right})"
            op_map = {"&&": "and", "||": "or"}
            py_op = op_map.get(expr.op, expr.op)
            return f"({left} {py_op} {right})"

        if isinstance(expr, IRCast):
            inner = self._emit_expr(expr.expr)
            t = expr.target_type
            if t == "String":
                return f"str({inner})"
            if t in ("int", "long", "short", "byte"):
                return f"int({inner})"
            if t in ("float", "double"):
                return f"float({inner})"
            if t == "boolean":
                return f"bool({inner})"
            if t == "char":
                return f"chr(int({inner}))"
            return inner

        if isinstance(expr, IRInstanceOf):
            py_t = _TYPE_MAP.get(expr.target_type, expr.target_type)
            return f"isinstance({self._emit_expr(expr.expr)}, {py_t})"

        if isinstance(expr, IRFieldAccess):
            if (
                expr.field_name == "length"
                and expr.receiver is not None
                and expr.receiver.ir_type.endswith("[]")
            ):
                return f"len({self._emit_expr(expr.receiver)})"
            if isinstance(expr.receiver, IRVar) and expr.receiver.name == "Math":
                if expr.field_name == "PI":
                    self._imports.add("import math")
                    return "math.pi"
                if expr.field_name == "E":
                    self._imports.add("import math")
                    return "math.e"
            if expr.receiver is None:
                return expr.field_name
            return f"{self._emit_expr(expr.receiver)}.{expr.field_name}"

        if isinstance(expr, IRArrayAccess):
            return f"{self._emit_expr(expr.array)}[{self._emit_expr(expr.index)}]"

        if isinstance(expr, IRCall):
            return self._emit_call(expr)

        if isinstance(expr, IRNewObject):
            args_str = ", ".join(self._emit_expr(a) for a in expr.args)
            if expr.class_name in ("ArrayList", "List"):
                return "[]"
            if expr.class_name == "String":
                return f"str({args_str})" if args_str else '""'
            if expr.class_name in _EXCEPTION_MAP:
                return f"{_EXCEPTION_MAP[expr.class_name]}({args_str})"
            return f"{expr.class_name}({args_str})"

        if isinstance(expr, IRNewArray):
            if expr.initializer is not None:
                elems = ", ".join(self._emit_expr(e) for e in expr.initializer)
                return f"[{elems}]"
            default_val = self._default_for(expr.element_type)
            return self._build_new_array(expr.dimensions, default_val)

        if isinstance(expr, IRArrayLiteral):
            elems = ", ".join(self._emit_expr(e) for e in expr.elements)
            return f"[{elems}]"

        if isinstance(expr, IRTernary):
            return (
                f"({self._emit_expr(expr.then_expr)} "
                f"if {self._emit_expr(expr.condition)} "
                f"else {self._emit_expr(expr.else_expr)})"
            )

        return "None"

    def _build_new_array(self, dimensions: List[Optional[IRExpr]], default_val: str) -> str:
        if not dimensions or dimensions[0] is None:
            return "[]"
        if len(dimensions) == 1:
            return f"[{default_val}] * {self._emit_expr(dimensions[0])}"
        inner = self._build_new_array(dimensions[1:], default_val)
        return f"[{inner} for _ in range({self._emit_expr(dimensions[0])})]"

    def _emit_call(self, call: IRCall) -> str:
        args = [self._emit_expr(a) for a in call.args]
        args_str = ", ".join(args)

        if call.callee_kind == "builtin":
            return self._emit_builtin_call(call, args, args_str)

        if call.receiver is not None:
            recv = self._emit_expr(call.receiver)
            return f"{recv}.{call.resolved_ir_name}({args_str})"
        return f"{call.resolved_ir_name}({args_str})"

    def _emit_builtin_call(self, call: IRCall, args: List[str], args_str: str) -> str:
        m = call.method_name
        recv_ir = call.receiver

        # System.out / System.err / System.exit / System.currentTimeMillis
        if isinstance(recv_ir, IRFieldAccess) and isinstance(recv_ir.receiver, IRVar) and recv_ir.receiver.name == "System":
            if recv_ir.field_name == "out":
                if m == "println":
                    return f"print({args_str})"
                if m == "print":
                    return f"print({args_str}, end='')" if args else "print('', end='')"
                if m == "printf" and args:
                    fmt = args[0]
                    rest = ", ".join(args[1:])
                    return f"print({fmt} % ({rest}), end='')" if rest else f"print({fmt}, end='')"
            if recv_ir.field_name == "err":
                self._imports.add("import sys")
                if m == "println":
                    return f"print({args_str}, file=sys.stderr)" if args else "print(file=sys.stderr)"
                if m == "print":
                    return f"print({args_str}, end='', file=sys.stderr)"

        if isinstance(recv_ir, IRVar) and recv_ir.name == "System":
            if m == "exit":
                self._imports.add("import sys")
                return f"sys.exit({args_str})"
            if m == "currentTimeMillis":
                self._imports.add("import time")
                return "int(time.time() * 1000)"

        # Math.*
        if isinstance(recv_ir, IRVar) and recv_ir.name == "Math":
            if m in ("abs", "max", "min", "round"):
                return f"{m}({args_str})"
            if m == "random":
                self._imports.add("import random")
                return "random.random()"
            if m in ("pow", "sqrt", "sin", "cos", "floor", "ceil"):
                self._imports.add("import math")
                return f"math.{m}({args_str})"

        recv = self._emit_expr(recv_ir) if recv_ir is not None else ""
        recv_type = recv_ir.ir_type.split("<")[0] if recv_ir is not None else ""

        # String методы
        if recv_type == "String":
            if m == "valueOf":
                return f"str({args_str})"
            if m == "length":
                return f"len({recv})"
            if m == "charAt" and len(args) == 1:
                return f"{recv}[{args[0]}]"
            if m == "substring":
                if len(args) == 1:
                    return f"{recv}[{args[0]}:]"
                if len(args) == 2:
                    return f"{recv}[{args[0]}:{args[1]}]"
            if m == "equals" and len(args) == 1:
                return f"({recv} == {args[0]})"
            if m == "equalsIgnoreCase" and len(args) == 1:
                return f"({recv}.lower() == {args[0]}.lower())"
            if m == "indexOf" and len(args) == 1:
                return f"{recv}.find({args[0]})"
            if m == "contains" and len(args) == 1:
                return f"({args[0]} in {recv})"
            if m == "trim":
                return f"{recv}.strip()"
            if m == "toLowerCase":
                return f"{recv}.lower()"
            if m == "toUpperCase":
                return f"{recv}.upper()"
            if m == "isEmpty":
                return f"(len({recv}) == 0)"
            if m == "split":
                return f"{recv}.split({args_str})"

        # List / ArrayList методы
        if recv_type in ("List", "ArrayList"):
            if m == "add":
                return f"{recv}.append({args_str})"
            if m == "get" and len(args) == 1:
                return f"{recv}[{args[0]}]"
            if m == "size":
                return f"len({recv})"
            if m == "isEmpty":
                return f"(len({recv}) == 0)"
            if m == "contains" and len(args) == 1:
                return f"({args[0]} in {recv})"
            if m == "remove" and len(args) == 1:
                return f"{recv}.pop({args[0]})"

        # Object / Exception
        if m == "toString":
            return f"str({recv})"
        if m == "equals" and len(args) == 1:
            return f"({recv} == {args[0]})"
        if m == "getMessage":
            return f"str({recv})"

        return f"{recv}.{m}({args_str})" if recv else f"{m}({args_str})"

    # =========================================================================
    # Вспомогательные функции
    # =========================================================================

    def _default_for(self, type_name: str) -> str:
        if type_name.endswith("[]"):
            return "[]"
        return _DEFAULT_VALUES.get(type_name, "None")

    def _map_exception(self, exc_name: str) -> str:
        return _EXCEPTION_MAP.get(exc_name, exc_name)

    def _map_type_for_isinstance(self, type_name: str) -> Optional[str]:
        if type_name.endswith("[]"):
            return "list"
        return _TYPE_MAP.get(type_name.split("<")[0])
