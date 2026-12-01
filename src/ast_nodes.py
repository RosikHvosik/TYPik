"""
Определения узлов абстрактного синтаксического дерева (AST) для Java.

Используются синтаксическим анализатором (Этап 2) и семантическим
анализатором (Этап 3), а также подготавливают типизированное дерево
для последующей генерации IR и кода Python.
"""

from dataclasses import dataclass, field, fields, is_dataclass
from enum import Enum
from typing import Any, List, Optional
from src.token import Position


@dataclass
class ASTNode:
    """Базовый узел AST с позицией в исходном коде."""
    position: Position = field(default_factory=lambda: Position(1, 1), kw_only=True)


@dataclass
class Annotation(ASTNode):
    """Аннотация Java, например @Override или @SuppressWarnings("unchecked")."""
    name: str
    arguments: List["Expr"] = field(default_factory=list)


@dataclass
class TypeRef(ASTNode):
    """Ссылка на тип (примитив, класс, generic, массив)."""
    name: str
    type_args: List["TypeRef"] = field(default_factory=list)
    array_dims: int = 0
    is_wildcard: bool = False
    wildcard_bound: Optional[str] = None  # "extends" | "super" | None

    def format_type(self) -> str:
        """Вернуть строковое представление типа."""
        if self.is_wildcard:
            if self.wildcard_bound and self.type_args:
                return f"? {self.wildcard_bound} {self.type_args[0].format_type()}"
            return "?"
        base = self.name
        if self.type_args:
            args = ", ".join(t.format_type() for t in self.type_args)
            base = f"{base}<{args}>"
        return base + "[]" * self.array_dims


# =============================================================================
# Программа и объявления верхнего уровня
# =============================================================================

@dataclass
class PackageDecl(ASTNode):
    """Объявление пакета: package com.example;"""
    name: str


@dataclass
class ImportDecl(ASTNode):
    """Объявление импорта: import java.util.*;"""
    path: str
    is_wildcard: bool = False
    is_static: bool = False


@dataclass
class VarDeclarator(ASTNode):
    """Декларатор переменной или поля: x = 5 или arr[]."""
    name: str
    array_dims: int = 0
    initializer: Optional["Expr"] = None


@dataclass
class Param(ASTNode):
    """Параметр метода или конструктора."""
    param_type: TypeRef
    name: str
    array_dims: int = 0
    is_varargs: bool = False
    is_final: bool = False


@dataclass
class EnumConstant(ASTNode):
    """Элемент перечисления enum."""
    name: str
    arguments: List["Expr"] = field(default_factory=list)


@dataclass
class FieldDecl(ASTNode):
    """Объявление поля класса."""
    var_type: TypeRef
    declarators: List[VarDeclarator]
    modifiers: List[str] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)


@dataclass
class MethodDecl(ASTNode):
    """Объявление метода или конструктора."""
    name: str
    return_type: Optional[TypeRef]  # None для конструктора
    params: List[Param] = field(default_factory=list)
    body: Optional["BlockStmt"] = None
    modifiers: List[str] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)
    throws_types: List[TypeRef] = field(default_factory=list)
    type_params: List[str] = field(default_factory=list)
    is_constructor: bool = False


@dataclass
class InitBlock(ASTNode):
    """Статический или экземплярный блок инициализации."""
    body: "BlockStmt"
    is_static: bool = False


@dataclass
class ClassDecl(ASTNode):
    """Объявление класса, интерфейса или перечисления (enum)."""
    name: str
    kind: str = "class"  # "class" | "interface" | "enum"
    modifiers: List[str] = field(default_factory=list)
    annotations: List[Annotation] = field(default_factory=list)
    type_params: List[str] = field(default_factory=list)
    superclass: Optional[TypeRef] = None
    interfaces: List[TypeRef] = field(default_factory=list)
    enum_constants: List[EnumConstant] = field(default_factory=list)
    members: List[ASTNode] = field(default_factory=list)


@dataclass
class Program(ASTNode):
    """Корневой узел AST файла исходного кода Java."""
    package_decl: Optional[PackageDecl] = None
    imports: List[ImportDecl] = field(default_factory=list)
    declarations: List[ClassDecl] = field(default_factory=list)


# =============================================================================
# Инструкции (Statements)
# =============================================================================

@dataclass
class Stmt(ASTNode):
    """Базовый узел инструкции."""


@dataclass
class EmptyStmt(Stmt):
    """Пустая инструкция `;`."""


@dataclass
class BlockStmt(Stmt):
    """Блок инструкций `{ ... }`."""
    statements: List[Stmt] = field(default_factory=list)


@dataclass
class VarDeclStmt(Stmt):
    """Объявление локальной переменной."""
    var_type: TypeRef
    declarators: List[VarDeclarator]
    is_final: bool = False


@dataclass
class ExprStmt(Stmt):
    """Инструкция-выражение."""
    expression: "Expr"


@dataclass
class IfStmt(Stmt):
    """Условный оператор if / else."""
    condition: "Expr"
    then_branch: Stmt
    else_branch: Optional[Stmt] = None


@dataclass
class WhileStmt(Stmt):
    """Цикл while."""
    condition: "Expr"
    body: Stmt


@dataclass
class DoWhileStmt(Stmt):
    """Цикл do-while."""
    body: Stmt
    condition: "Expr"


@dataclass
class ForStmt(Stmt):
    """Классический цикл for (init; condition; update)."""
    init: Any  # Optional[VarDeclStmt | List[Expr]]
    condition: Optional["Expr"]
    update: List["Expr"]
    body: Stmt


@dataclass
class ForEachStmt(Stmt):
    """Цикл for-each: for (Type item : iterable)."""
    var_type: TypeRef
    var_name: str
    iterable: "Expr"
    body: Stmt
    is_final: bool = False


@dataclass
class SwitchCase(ASTNode):
    """Ветвь case или default внутри switch."""
    labels: List[Optional["Expr"]]  # None обозначает default
    statements: List[Stmt] = field(default_factory=list)


@dataclass
class SwitchStmt(Stmt):
    """Оператор switch."""
    expression: "Expr"
    cases: List[SwitchCase] = field(default_factory=list)


@dataclass
class ReturnStmt(Stmt):
    """Инструкция return."""
    value: Optional["Expr"] = None


@dataclass
class BreakStmt(Stmt):
    """Инструкция break."""
    label: Optional[str] = None


@dataclass
class ContinueStmt(Stmt):
    """Инструкция continue."""
    label: Optional[str] = None


@dataclass
class ThrowStmt(Stmt):
    """Инструкция throw."""
    expression: "Expr"


@dataclass
class CatchClause(ASTNode):
    """Секция catch в try-catch."""
    exception_types: List[TypeRef]
    var_name: str
    body: BlockStmt


@dataclass
class TryStmt(Stmt):
    """Блок try / catch / finally."""
    try_block: BlockStmt
    catches: List[CatchClause] = field(default_factory=list)
    finally_block: Optional[BlockStmt] = None
    resources: List[VarDeclStmt] = field(default_factory=list)


@dataclass
class AssertStmt(Stmt):
    """Инструкция assert condition [: message];"""
    condition: "Expr"
    message: Optional["Expr"] = None


@dataclass
class SynchronizedStmt(Stmt):
    """Блок synchronized (lock) { ... }."""
    lock: "Expr"
    body: BlockStmt


# =============================================================================
# Выражения (Expressions)
# =============================================================================

@dataclass
class Expr(ASTNode):
    """Базовый узел выражения. `resolved_type` заполняется на этапе 3."""
    resolved_type: Any = field(default=None, kw_only=True, repr=False)


@dataclass
class LiteralExpr(Expr):
    """Литерал (число, строка, символ, boolean, null)."""
    value: Any
    literal_type: str  # int | long | float | double | string | char | boolean | null
    lexeme: str = ""


@dataclass
class IdentifierExpr(Expr):
    """Обращение к идентификатору."""
    name: str


@dataclass
class ThisExpr(Expr):
    """Ключевое слово this."""


@dataclass
class SuperExpr(Expr):
    """Ключевое слово super."""


@dataclass
class BinaryExpr(Expr):
    """Бинарная операция."""
    left: Expr
    operator: str
    right: Expr


@dataclass
class UnaryExpr(Expr):
    """Унарная операция (префиксная или постфиксная)."""
    operator: str
    operand: Expr
    is_postfix: bool = False


@dataclass
class AssignExpr(Expr):
    """Операция присваивания (=, +=, -=, ...)."""
    target: Expr
    operator: str
    value: Expr


@dataclass
class TernaryExpr(Expr):
    """Тернарный оператор cond ? then_expr : else_expr."""
    condition: Expr
    then_expr: Expr
    else_expr: Expr


@dataclass
class CallExpr(Expr):
    """Вызов метода или конструктора."""
    callee: Expr
    arguments: List[Expr] = field(default_factory=list)
    type_args: List[TypeRef] = field(default_factory=list)


@dataclass
class MemberAccessExpr(Expr):
    """Доступ к члену объекта/класса: obj.member."""
    obj: Expr
    member: str


@dataclass
class IndexAccessExpr(Expr):
    """Индексация массива: arr[index]."""
    array: Expr
    index: Expr


@dataclass
class ArrayInitExpr(Expr):
    """Инициализатор массива: {1, 2, 3}."""
    elements: List[Expr] = field(default_factory=list)


@dataclass
class NewObjectExpr(Expr):
    """Создание экземпляра: new MyClass(args) [{ ... }]."""
    type_ref: TypeRef
    arguments: List[Expr] = field(default_factory=list)
    anonymous_members: Optional[List[ASTNode]] = None


@dataclass
class NewArrayExpr(Expr):
    """Создание массива: new int[10] или new int[]{1, 2}."""
    element_type: TypeRef
    dimensions: List[Optional[Expr]] = field(default_factory=list)
    initializer: Optional[ArrayInitExpr] = None


@dataclass
class CastExpr(Expr):
    """Приведение типа: (int) x."""
    target_type: TypeRef
    expression: Expr


@dataclass
class InstanceOfExpr(Expr):
    """Проверка типа: obj instanceof String."""
    expression: Expr
    target_type: TypeRef


# =============================================================================
# Сериализация и форматирование AST
# =============================================================================

def ast_to_dict(node: Any) -> Any:
    """Преобразовать узел AST в JSON-совместимый словарь."""
    if node is None:
        return None
    if isinstance(node, Enum):
        return node.name
    if isinstance(node, Position):
        return {"line": node.line, "column": node.column}
    if isinstance(node, list):
        return [ast_to_dict(item) for item in node]
    if is_dataclass(node):
        result = {"node": type(node).__name__}
        for f in fields(node):
            val = getattr(node, f.name)
            if f.name == "resolved_type":
                if val is not None:
                    result["resolved_type"] = str(val)
                continue
            result[f.name] = ast_to_dict(val)
        return result
    return node


def format_ast(node: Any, indent: int = 0) -> str:
    """Вернуть человекочитаемое текстовое представление AST."""
    pad = "  " * indent
    if node is None:
        return f"{pad}None"
    if isinstance(node, list):
        if not node:
            return f"{pad}[]"
        return "\n".join(format_ast(item, indent) for item in node)
    if not is_dataclass(node):
        return f"{pad}{repr(node)}"

    name = type(node).__name__
    pos = getattr(node, "position", None)
    pos_str = f" @{pos}" if isinstance(pos, Position) else ""
    resolved = getattr(node, "resolved_type", None)
    type_str = f" : {resolved}" if resolved is not None else ""

    scalar_parts = []
    child_fields = []
    for f in fields(node):
        if f.name in ("position", "resolved_type"):
            continue
        val = getattr(node, f.name)
        if val is None or isinstance(val, (str, int, float, bool)):
            scalar_parts.append(f"{f.name}={val!r}")
        elif isinstance(val, list) and not val:
            continue
        else:
            child_fields.append((f.name, val))

    header = f"{pad}{name}({', '.join(scalar_parts)}){type_str}{pos_str}"
    if not child_fields:
        return header

    lines = [header]
    for fname, fval in child_fields:
        if isinstance(fval, list):
            lines.append(f"{pad}  {fname}:")
            for item in fval:
                lines.append(format_ast(item, indent + 2))
        else:
            lines.append(f"{pad}  {fname}:")
            lines.append(format_ast(fval, indent + 2))
    return "\n".join(lines)
