"""
Узлы промежуточного представления (IR) — Этап 4 транслятора Java в Python.

Структурированный высокоуровневый IR с явной типизацией выражений,
разрешёнными именами полей/методов, разведённой перегрузкой и
пониженными операциями (++/--, +=, строковая конкатенация, int-деление).
"""

from dataclasses import dataclass, field, fields, is_dataclass
from typing import Any, List, Optional


# =============================================================================
# Программа, классы, поля и методы
# =============================================================================

@dataclass
class IRParam:
    """Параметр метода или конструктора в IR."""
    name: str
    param_type: str
    is_varargs: bool = False


@dataclass
class IRField:
    """Поле класса в IR."""
    name: str
    field_type: str
    is_static: bool = False
    is_final: bool = False
    initializer: Optional["IRExpr"] = None


@dataclass
class IRMethod:
    """Метод или конструктор в IR."""
    name: str
    ir_name: str  # Уникальное имя с учётом перегрузки (напр., add или add__int_int)
    params: List[IRParam] = field(default_factory=list)
    return_type: str = "void"
    is_static: bool = False
    is_constructor: bool = False
    is_abstract: bool = False
    body: List["IRStmt"] = field(default_factory=list)


@dataclass
class IRClass:
    """Класс, интерфейс или перечисление в IR."""
    name: str
    kind: str = "class"  # "class" | "interface" | "enum"
    superclass: Optional[str] = None
    interfaces: List[str] = field(default_factory=list)
    enum_constants: List[str] = field(default_factory=list)
    fields: List[IRField] = field(default_factory=list)
    methods: List[IRMethod] = field(default_factory=list)
    static_init: List["IRStmt"] = field(default_factory=list)
    nested_classes: List["IRClass"] = field(default_factory=list)


@dataclass
class IRProgram:
    """Корневой модуль IR."""
    package_name: Optional[str] = None
    imports: List[str] = field(default_factory=list)
    classes: List[IRClass] = field(default_factory=list)
    entry_class: Optional[str] = None


# =============================================================================
# IR-инструкции (Statements)
# =============================================================================

@dataclass
class IRStmt:
    """Базовый узел IR-инструкции."""


@dataclass
class IRVarDecl(IRStmt):
    """Объявление локальной переменной."""
    name: str
    var_type: str
    initializer: Optional["IRExpr"] = None


@dataclass
class IRAssign(IRStmt):
    """Присваивание target = value."""
    target: "IRExpr"
    value: "IRExpr"


@dataclass
class IRExprStmt(IRStmt):
    """Инструкция-выражение (обычно вызов метода)."""
    expr: "IRExpr"


@dataclass
class IRIf(IRStmt):
    """Условное ветвление."""
    condition: "IRExpr"
    then_body: List[IRStmt] = field(default_factory=list)
    else_body: List[IRStmt] = field(default_factory=list)


@dataclass
class IRWhile(IRStmt):
    """Нормализованный цикл while (для while и классического for)."""
    condition: "IRExpr"
    body: List[IRStmt] = field(default_factory=list)
    post_body: List[IRStmt] = field(default_factory=list)


@dataclass
class IRDoWhile(IRStmt):
    """Цикл с постусловием do-while."""
    body: List[IRStmt] = field(default_factory=list)
    condition: "IRExpr" = None  # type: ignore[assignment]


@dataclass
class IRForEach(IRStmt):
    """Цикл итерации по коллекции или массиву."""
    var_name: str
    var_type: str
    iterable: "IRExpr"
    body: List[IRStmt] = field(default_factory=list)


@dataclass
class IRSwitchCase:
    """Ветвь switch в IR."""
    labels: List[Optional["IRExpr"]]  # None = default
    body: List[IRStmt] = field(default_factory=list)


@dataclass
class IRSwitch(IRStmt):
    """Оператор выбора switch."""
    expression: "IRExpr"
    cases: List[IRSwitchCase] = field(default_factory=list)


@dataclass
class IRReturn(IRStmt):
    """Возврат из метода."""
    value: Optional["IRExpr"] = None


@dataclass
class IRBreak(IRStmt):
    """Выход из цикла или switch."""
    label: Optional[str] = None


@dataclass
class IRContinue(IRStmt):
    """Переход к следующей итерации цикла."""
    label: Optional[str] = None


@dataclass
class IRThrow(IRStmt):
    """Выброс исключения."""
    exception: "IRExpr"


@dataclass
class IRCatch:
    """Обработчик исключений в IR."""
    exception_types: List[str]
    var_name: str
    body: List[IRStmt] = field(default_factory=list)


@dataclass
class IRTry(IRStmt):
    """Блок обработки исключений try / catch / finally."""
    try_body: List[IRStmt] = field(default_factory=list)
    catches: List[IRCatch] = field(default_factory=list)
    finally_body: List[IRStmt] = field(default_factory=list)


@dataclass
class IRAssert(IRStmt):
    """Проверка assert."""
    condition: "IRExpr"
    message: Optional["IRExpr"] = None


# =============================================================================
# IR-выражения (Expressions)
# =============================================================================

@dataclass
class IRExpr:
    """Базовый узел типизированного IR-выражения."""
    ir_type: str = "void"


@dataclass
class IRConst(IRExpr):
    """Константа."""
    value: Any = None


@dataclass
class IRVar(IRExpr):
    """Обращение к переменной, параметру или имени класса."""
    name: str = ""


@dataclass
class IRTemp(IRExpr):
    """Временная переменная, сгенерированная при понижении выражений."""
    name: str = ""


@dataclass
class IRThis(IRExpr):
    """Ссылка на текущий экземпляр."""


@dataclass
class IRSuper(IRExpr):
    """Ссылка на базовый класс."""


@dataclass
class IRBinaryOp(IRExpr):
    """Бинарная операция с явной семантикой деления и конкатенации."""
    op: str = ""
    left: IRExpr = None  # type: ignore[assignment]
    right: IRExpr = None  # type: ignore[assignment]
    is_string_concat: bool = False
    is_int_div: bool = False


@dataclass
class IRUnaryOp(IRExpr):
    """Унарная операция (-, +, !, ~)."""
    op: str = ""
    operand: IRExpr = None  # type: ignore[assignment]


@dataclass
class IRCast(IRExpr):
    """Явное приведение типа."""
    target_type: str = ""
    expr: IRExpr = None  # type: ignore[assignment]


@dataclass
class IRInstanceOf(IRExpr):
    """Проверка принадлежности типу."""
    expr: IRExpr = None  # type: ignore[assignment]
    target_type: str = ""


@dataclass
class IRFieldAccess(IRExpr):
    """Доступ к полю объекта или класса."""
    receiver: Optional[IRExpr] = None
    field_name: str = ""
    is_static: bool = False


@dataclass
class IRArrayAccess(IRExpr):
    """Индексация массива."""
    array: IRExpr = None  # type: ignore[assignment]
    index: IRExpr = None  # type: ignore[assignment]


@dataclass
class IRCall(IRExpr):
    """Вызов метода."""
    callee_kind: str = "instance"  # "instance" | "static" | "super" | "builtin"
    receiver: Optional[IRExpr] = None
    method_name: str = ""
    resolved_ir_name: str = ""
    args: List[IRExpr] = field(default_factory=list)


@dataclass
class IRNewObject(IRExpr):
    """Создание экземпляра класса."""
    class_name: str = ""
    args: List[IRExpr] = field(default_factory=list)


@dataclass
class IRNewArray(IRExpr):
    """Создание массива."""
    element_type: str = ""
    dimensions: List[Optional[IRExpr]] = field(default_factory=list)
    initializer: Optional[List[IRExpr]] = None


@dataclass
class IRArrayLiteral(IRExpr):
    """Инициализатор массива {e1, e2, ...}."""
    elements: List[IRExpr] = field(default_factory=list)


@dataclass
class IRTernary(IRExpr):
    """Тернарное выражение."""
    condition: IRExpr = None  # type: ignore[assignment]
    then_expr: IRExpr = None  # type: ignore[assignment]
    else_expr: IRExpr = None  # type: ignore[assignment]


# =============================================================================
# Сериализация и текстовый дамп IR
# =============================================================================

def ir_to_dict(node: Any) -> Any:
    """Преобразовать узел IR в JSON-совместимый словарь."""
    if node is None:
        return None
    if isinstance(node, list):
        return [ir_to_dict(item) for item in node]
    if is_dataclass(node):
        out = {"ir": type(node).__name__}
        for f in fields(node):
            out[f.name] = ir_to_dict(getattr(node, f.name))
        return out
    return node


def format_ir_expr(expr: IRExpr) -> str:
    """Отформатировать IR-выражение в компактный псевдокод."""
    if isinstance(expr, IRConst):
        return "null" if expr.ir_type == "null" else repr(expr.value)
    if isinstance(expr, (IRVar, IRTemp)):
        return expr.name
    if isinstance(expr, IRThis):
        return "this"
    if isinstance(expr, IRSuper):
        return "super"
    if isinstance(expr, IRUnaryOp):
        return f"({expr.op}{format_ir_expr(expr.operand)})"
    if isinstance(expr, IRBinaryOp):
        op = "//" if expr.is_int_div else expr.op
        return f"({format_ir_expr(expr.left)} {op} {format_ir_expr(expr.right)})"
    if isinstance(expr, IRCast):
        return f"cast<{expr.target_type}>({format_ir_expr(expr.expr)})"
    if isinstance(expr, IRInstanceOf):
        return f"({format_ir_expr(expr.expr)} instanceof {expr.target_type})"
    if isinstance(expr, IRFieldAccess):
        recv = format_ir_expr(expr.receiver) if expr.receiver else "<global>"
        return f"{recv}.{expr.field_name}"
    if isinstance(expr, IRArrayAccess):
        return f"{format_ir_expr(expr.array)}[{format_ir_expr(expr.index)}]"
    if isinstance(expr, IRCall):
        args_str = ", ".join(format_ir_expr(a) for a in expr.args)
        recv = f"{format_ir_expr(expr.receiver)}." if expr.receiver else ""
        return f"{recv}{expr.resolved_ir_name}({args_str})"
    if isinstance(expr, IRNewObject):
        args_str = ", ".join(format_ir_expr(a) for a in expr.args)
        return f"new {expr.class_name}({args_str})"
    if isinstance(expr, IRNewArray):
        if expr.initializer is not None:
            elems = ", ".join(format_ir_expr(e) for e in expr.initializer)
            return f"new {expr.element_type}[]{{{elems}}}"
        dims = "".join(f"[{format_ir_expr(d) if d else ''}]" for d in expr.dimensions)
        return f"new {expr.element_type}{dims}"
    if isinstance(expr, IRArrayLiteral):
        elems = ", ".join(format_ir_expr(e) for e in expr.elements)
        return f"[{elems}]"
    if isinstance(expr, IRTernary):
        return (
            f"({format_ir_expr(expr.condition)} ? "
            f"{format_ir_expr(expr.then_expr)} : {format_ir_expr(expr.else_expr)})"
        )
    return repr(expr)


def _format_ir_stmts(stmts: List[IRStmt], indent: int) -> List[str]:
    pad = "  " * indent
    lines: List[str] = []
    for s in stmts:
        if isinstance(s, IRVarDecl):
            init = f" = {format_ir_expr(s.initializer)}" if s.initializer else ""
            lines.append(f"{pad}var {s.name}: {s.var_type}{init}")
        elif isinstance(s, IRAssign):
            lines.append(f"{pad}{format_ir_expr(s.target)} = {format_ir_expr(s.value)}")
        elif isinstance(s, IRExprStmt):
            lines.append(f"{pad}{format_ir_expr(s.expr)}")
        elif isinstance(s, IRReturn):
            val = f" {format_ir_expr(s.value)}" if s.value else ""
            lines.append(f"{pad}return{val}")
        elif isinstance(s, IRBreak):
            lines.append(f"{pad}break")
        elif isinstance(s, IRContinue):
            lines.append(f"{pad}continue")
        elif isinstance(s, IRThrow):
            lines.append(f"{pad}throw {format_ir_expr(s.exception)}")
        elif isinstance(s, IRAssert):
            msg = f", {format_ir_expr(s.message)}" if s.message else ""
            lines.append(f"{pad}assert {format_ir_expr(s.condition)}{msg}")
        elif isinstance(s, IRIf):
            lines.append(f"{pad}if {format_ir_expr(s.condition)}:")
            lines.extend(_format_ir_stmts(s.then_body, indent + 1))
            if s.else_body:
                lines.append(f"{pad}else:")
                lines.extend(_format_ir_stmts(s.else_body, indent + 1))
        elif isinstance(s, IRWhile):
            lines.append(f"{pad}while {format_ir_expr(s.condition)}:")
            lines.extend(_format_ir_stmts(s.body, indent + 1))
            if s.post_body:
                lines.append(f"{pad}  # post_body:")
                lines.extend(_format_ir_stmts(s.post_body, indent + 1))
        elif isinstance(s, IRDoWhile):
            lines.append(f"{pad}do:")
            lines.extend(_format_ir_stmts(s.body, indent + 1))
            lines.append(f"{pad}while {format_ir_expr(s.condition)}")
        elif isinstance(s, IRForEach):
            lines.append(
                f"{pad}foreach {s.var_name}: {s.var_type} in {format_ir_expr(s.iterable)}:"
            )
            lines.extend(_format_ir_stmts(s.body, indent + 1))
        elif isinstance(s, IRSwitch):
            lines.append(f"{pad}switch {format_ir_expr(s.expression)}:")
            for c in s.cases:
                lbls = ", ".join(
                    "default" if l is None else format_ir_expr(l) for l in c.labels
                )
                lines.append(f"{pad}  case {lbls}:")
                lines.extend(_format_ir_stmts(c.body, indent + 2))
        elif isinstance(s, IRTry):
            lines.append(f"{pad}try:")
            lines.extend(_format_ir_stmts(s.try_body, indent + 1))
            for c in s.catches:
                lines.append(f"{pad}catch ({' | '.join(c.exception_types)} {c.var_name}):")
                lines.extend(_format_ir_stmts(c.body, indent + 1))
            if s.finally_body:
                lines.append(f"{pad}finally:")
                lines.extend(_format_ir_stmts(s.finally_body, indent + 1))
    return lines


def format_ir(program: IRProgram) -> str:
    """Вернуть читаемый листинг IR-программы."""
    lines: List[str] = []
    if program.package_name:
        lines.append(f"package {program.package_name}")
    if program.entry_class:
        lines.append(f"entry {program.entry_class}")

    def fmt_class(cls: IRClass, indent: int) -> None:
        pad = "  " * indent
        ext = f" extends {cls.superclass}" if cls.superclass else ""
        lines.append(f"{pad}{cls.kind} {cls.name}{ext}:")
        for f in cls.fields:
            mods = ("static " if f.is_static else "") + ("final " if f.is_final else "")
            init = f" = {format_ir_expr(f.initializer)}" if f.initializer else ""
            lines.append(f"{pad}  field {mods}{f.name}: {f.field_type}{init}")
        if cls.static_init:
            lines.append(f"{pad}  static_init:")
            lines.extend(_format_ir_stmts(cls.static_init, indent + 2))
        for m in cls.methods:
            pstr = ", ".join(f"{p.name}: {p.param_type}" for p in m.params)
            s_flag = "static " if m.is_static else ""
            lines.append(f"{pad}  {s_flag}def {m.ir_name}({pstr}) -> {m.return_type}:")
            lines.extend(_format_ir_stmts(m.body, indent + 2))
        for nested in cls.nested_classes:
            fmt_class(nested, indent + 1)

    for cls in program.classes:
        fmt_class(cls, 0)
    return "\n".join(lines)
