"""
Семантический анализатор (Semantic Analyzer) для Java — Этап 3 транслятора.

Выполняет двухпроходный анализ AST:
1. Регистрация типов (классов, интерфейсов, enum), полей и сигнатур методов;
   проверка дублирования объявлений и циклического наследования.
2. Построение вложенных областей видимости (таблицы символов), вывод и проверка
   типов выражений, проверка контекстных ограничений (return-пути, break/continue,
   final, static-контекст) и аннотирование узлов AST полем `resolved_type`.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple
from src.token import Position
from src.ast_nodes import (
    ArrayInitExpr,
    AssertStmt,
    AssignExpr,
    BinaryExpr,
    BlockStmt,
    BreakStmt,
    CallExpr,
    CastExpr,
    ClassDecl,
    ContinueStmt,
    DoWhileStmt,
    EmptyStmt,
    Expr,
    ExprStmt,
    FieldDecl,
    ForEachStmt,
    ForStmt,
    IdentifierExpr,
    IfStmt,
    IndexAccessExpr,
    InitBlock,
    InstanceOfExpr,
    LiteralExpr,
    MemberAccessExpr,
    MethodDecl,
    NewArrayExpr,
    NewObjectExpr,
    Program,
    ReturnStmt,
    Stmt,
    SuperExpr,
    SwitchStmt,
    SynchronizedStmt,
    TernaryExpr,
    ThisExpr,
    ThrowStmt,
    TryStmt,
    TypeRef,
    UnaryExpr,
    VarDeclStmt,
    WhileStmt,
)


# =============================================================================
# Система типов
# =============================================================================

PRIMITIVE_TYPES = frozenset({
    "boolean", "byte", "short", "char", "int", "long", "float", "double",
})
INTEGRAL_TYPES = frozenset({"byte", "short", "char", "int", "long"})
NUMERIC_TYPES = frozenset({"byte", "short", "char", "int", "long", "float", "double"})
WIDENING_RANK = {
    "byte": 1,
    "short": 2,
    "int": 3,
    "long": 4,
    "float": 5,
    "double": 6,
}


@dataclass(frozen=True)
class TypeInfo:
    """Представление семантического типа."""
    name: str
    array_dims: int = 0
    type_args: Tuple["TypeInfo", ...] = ()

    @classmethod
    def unknown(cls) -> "TypeInfo":
        return cls("<unknown>")

    @classmethod
    def void(cls) -> "TypeInfo":
        return cls("void")

    @classmethod
    def null(cls) -> "TypeInfo":
        return cls("null")

    def is_unknown(self) -> bool:
        return self.name == "<unknown>"

    def is_void(self) -> bool:
        return self.array_dims == 0 and self.name == "void"

    def is_null(self) -> bool:
        return self.array_dims == 0 and self.name == "null"

    def is_primitive(self) -> bool:
        return self.array_dims == 0 and self.name in PRIMITIVE_TYPES

    def is_numeric(self) -> bool:
        return self.array_dims == 0 and self.name in NUMERIC_TYPES

    def is_integral(self) -> bool:
        return self.array_dims == 0 and self.name in INTEGRAL_TYPES

    def is_boolean(self) -> bool:
        return self.array_dims == 0 and self.name == "boolean"

    def is_string(self) -> bool:
        return self.array_dims == 0 and self.name == "String"

    def is_array(self) -> bool:
        return self.array_dims > 0

    def is_reference(self) -> bool:
        return self.array_dims > 0 or (
            not self.is_primitive() and not self.is_void() and not self.is_unknown()
        )

    def element_type(self) -> "TypeInfo":
        if self.array_dims <= 0:
            return TypeInfo.unknown()
        return TypeInfo(self.name, self.array_dims - 1, self.type_args)

    def __str__(self) -> str:
        base = self.name
        if self.type_args:
            args = ", ".join(str(t) for t in self.type_args)
            base = f"{base}<{args}>"
        return base + "[]" * self.array_dims


# =============================================================================
# Таблица символов и области видимости
# =============================================================================

class SymbolKind(Enum):
    CLASS = "CLASS"
    INTERFACE = "INTERFACE"
    ENUM = "ENUM"
    FIELD = "FIELD"
    METHOD = "METHOD"
    CONSTRUCTOR = "CONSTRUCTOR"
    PARAMETER = "PARAMETER"
    LOCAL_VAR = "LOCAL_VAR"


@dataclass
class Symbol:
    """Запись в таблице символов."""
    name: str
    kind: SymbolKind
    type_info: TypeInfo
    position: Position
    modifiers: List[str] = field(default_factory=list)
    is_final: bool = False
    is_static: bool = False
    param_types: List[TypeInfo] = field(default_factory=list)
    is_varargs: bool = False

    def signature(self) -> str:
        params = ", ".join(str(p) for p in self.param_types)
        return f"{self.name}({params})"


@dataclass
class ClassInfo:
    """Метаданные класса, интерфейса или перечисления."""
    name: str
    kind: str  # "class" | "interface" | "enum"
    position: Position
    modifiers: List[str] = field(default_factory=list)
    superclass_name: Optional[str] = None
    interface_names: List[str] = field(default_factory=list)
    fields: Dict[str, Symbol] = field(default_factory=dict)
    methods: Dict[str, List[Symbol]] = field(default_factory=dict)
    constructors: List[Symbol] = field(default_factory=list)
    nested_types: Dict[str, "ClassInfo"] = field(default_factory=dict)
    is_builtin: bool = False


class Scope:
    """Иерархическая область видимости (глобальная, класс, метод, блок, цикл)."""

    def __init__(
        self,
        kind: str,
        parent: Optional["Scope"] = None,
        class_info: Optional[ClassInfo] = None,
        return_type: Optional[TypeInfo] = None,
        is_static_context: bool = False,
    ):
        self.kind = kind
        self.parent = parent
        self.class_info = class_info
        self.return_type = return_type
        self.is_static_context = is_static_context
        self.symbols: Dict[str, Symbol] = {}
        self.children: List["Scope"] = []
        if parent is not None:
            parent.children.append(self)

    def define(self, symbol: Symbol) -> bool:
        """Добавить символ в текущую область. Возвращает False при дубликате."""
        if symbol.name in self.symbols:
            return False
        self.symbols[symbol.name] = symbol
        return True

    def lookup_local(self, name: str) -> Optional[Symbol]:
        return self.symbols.get(name)

    def lookup(self, name: str) -> Optional[Symbol]:
        if name in self.symbols:
            return self.symbols[name]
        if self.parent is not None:
            return self.parent.lookup(name)
        return None

    def lookup_in_method_chain(self, name: str) -> Optional[Symbol]:
        """Поиск локальной переменной/параметра в пределах текущего метода."""
        if self.kind in ("block", "loop", "switch", "method"):
            if name in self.symbols:
                return self.symbols[name]
            if self.kind != "method" and self.parent is not None:
                return self.parent.lookup_in_method_chain(name)
        return None

    def enclosing_class(self) -> Optional[ClassInfo]:
        if self.class_info is not None:
            return self.class_info
        if self.parent is not None:
            return self.parent.enclosing_class()
        return None

    def enclosing_return_type(self) -> Optional[TypeInfo]:
        if self.return_type is not None:
            return self.return_type
        if self.parent is not None:
            return self.parent.enclosing_return_type()
        return None

    def is_static(self) -> bool:
        if self.kind in ("method", "init_block"):
            return self.is_static_context
        if self.parent is not None:
            return self.parent.is_static()
        return False

    def in_loop(self) -> bool:
        if self.kind == "loop":
            return True
        if self.kind in ("method", "class", "global"):
            return False
        return self.parent.in_loop() if self.parent else False

    def in_switch(self) -> bool:
        if self.kind == "switch":
            return True
        if self.kind in ("method", "class", "global"):
            return False
        return self.parent.in_switch() if self.parent else False


@dataclass
class SemanticResult:
    """Результат семантического анализа."""
    ast: Program
    global_scope: Scope
    classes: Dict[str, ClassInfo]
    errors: List[str]

    def has_errors(self) -> bool:
        return len(self.errors) > 0

    def to_dict(self) -> dict:
        """Сформировать сводку таблицы символов и ошибок в виде словаря."""
        user_classes = {}
        for cname, cinfo in self.classes.items():
            if cinfo.is_builtin:
                continue
            user_classes[cname] = {
                "kind": cinfo.kind,
                "superclass": cinfo.superclass_name,
                "interfaces": cinfo.interface_names,
                "fields": {
                    fname: str(fsym.type_info) for fname, fsym in cinfo.fields.items()
                },
                "methods": {
                    mname: [
                        {
                            "signature": m.signature(),
                            "return_type": str(m.type_info),
                            "modifiers": m.modifiers,
                        }
                        for m in overloads
                    ]
                    for mname, overloads in cinfo.methods.items()
                },
                "constructors": [c.signature() for c in cinfo.constructors],
            }
        return {
            "classes": user_classes,
            "errors": self.errors,
            "error_count": len(self.errors),
        }


# =============================================================================
# Семантический анализатор
# =============================================================================

class SemanticAnalyzer:
    """Двухпроходный семантический анализатор для Java AST."""

    def __init__(self):
        self.errors: List[str] = []
        self.global_scope = Scope("global")
        self.classes: Dict[str, ClassInfo] = {}
        self.class_ast_map: Dict[int, ClassInfo] = {}
        self._register_builtins()

    def analyze(self, program: Program) -> SemanticResult:
        """Выполнить полный семантический анализ AST."""
        self.errors = []
        self.global_scope = Scope("global")
        self.classes = {}
        self.class_ast_map = {}
        self._register_builtins()

        # Проход 1: сбор всех классов, полей и сигнатур методов
        for decl in program.declarations:
            self._collect_class(decl, self.global_scope, prefix="")

        self._validate_inheritance()

        # Проход 2: анализ тел методов, блоков и проверка типов
        for decl in program.declarations:
            self._analyze_class(decl, self.global_scope)

        return SemanticResult(
            ast=program,
            global_scope=self.global_scope,
            classes=self.classes,
            errors=self.errors.copy(),
        )

    def has_errors(self) -> bool:
        return len(self.errors) > 0

    def get_errors(self) -> List[str]:
        return self.errors.copy()

    def _report_error(self, message: str, position: Position) -> None:
        self.errors.append(f"Semantic error at {position}: {message}")

    # =========================================================================
    # Предзагруженные стандартные типы Java
    # =========================================================================

    def _register_builtins(self) -> None:
        pos = Position(0, 0)

        def add_builtin_class(
            name: str,
            kind: str = "class",
            superclass: Optional[str] = "Object",
            interfaces: Optional[List[str]] = None,
            fields: Optional[List[Tuple[str, TypeInfo, bool]]] = None,
            methods: Optional[List[Tuple[str, TypeInfo, List[TypeInfo], bool, bool]]] = None,
            constructors: Optional[List[List[TypeInfo]]] = None,
        ) -> ClassInfo:
            info = ClassInfo(
                name=name,
                kind=kind,
                position=pos,
                superclass_name=superclass if name != "Object" else None,
                interface_names=interfaces or [],
                is_builtin=True,
            )
            for fname, ftype, is_stat in (fields or []):
                info.fields[fname] = Symbol(
                    name=fname,
                    kind=SymbolKind.FIELD,
                    type_info=ftype,
                    position=pos,
                    is_static=is_stat,
                    is_final=True,
                )
            for mname, rtype, ptypes, is_stat, is_varargs in (methods or []):
                sym = Symbol(
                    name=mname,
                    kind=SymbolKind.METHOD,
                    type_info=rtype,
                    position=pos,
                    is_static=is_stat,
                    param_types=ptypes,
                    is_varargs=is_varargs,
                )
                info.methods.setdefault(mname, []).append(sym)
            for ptypes in (constructors or [[]]):
                info.constructors.append(Symbol(
                    name=name,
                    kind=SymbolKind.CONSTRUCTOR,
                    type_info=TypeInfo(name),
                    position=pos,
                    param_types=ptypes,
                ))
            self.classes[name] = info
            sym_kind = (
                SymbolKind.INTERFACE if kind == "interface"
                else SymbolKind.ENUM if kind == "enum"
                else SymbolKind.CLASS
            )
            self.global_scope.define(Symbol(name=name, kind=sym_kind, type_info=TypeInfo(name), position=pos))
            return info

        t_obj = TypeInfo("Object")
        t_str = TypeInfo("String")
        t_int = TypeInfo("int")
        t_dbl = TypeInfo("double")
        t_lng = TypeInfo("long")
        t_bool = TypeInfo("boolean")
        t_char = TypeInfo("char")
        t_void = TypeInfo.void()

        add_builtin_class(
            "Object",
            superclass=None,
            methods=[
                ("toString", t_str, [], False, False),
                ("equals", t_bool, [t_obj], False, False),
                ("hashCode", t_int, [], False, False),
                ("getClass", t_obj, [], False, False),
            ],
        )
        add_builtin_class(
            "String",
            methods=[
                ("length", t_int, [], False, False),
                ("charAt", t_char, [t_int], False, False),
                ("substring", t_str, [t_int], False, False),
                ("substring", t_str, [t_int, t_int], False, False),
                ("equals", t_bool, [t_obj], False, False),
                ("equalsIgnoreCase", t_bool, [t_str], False, False),
                ("indexOf", t_int, [t_str], False, False),
                ("contains", t_bool, [t_str], False, False),
                ("trim", t_str, [], False, False),
                ("toLowerCase", t_str, [], False, False),
                ("toUpperCase", t_str, [], False, False),
                ("isEmpty", t_bool, [], False, False),
                ("split", TypeInfo("String", array_dims=1), [t_str], False, False),
                ("valueOf", t_str, [t_obj], True, False),
                ("valueOf", t_str, [t_int], True, False),
                ("valueOf", t_str, [t_dbl], True, False),
                ("valueOf", t_str, [t_bool], True, False),
            ],
            constructors=[[], [t_str]],
        )
        add_builtin_class(
            "PrintStream",
            methods=[
                ("println", t_void, [], False, False),
                ("println", t_void, [t_obj], False, False),
                ("println", t_void, [t_str], False, False),
                ("println", t_void, [t_int], False, False),
                ("println", t_void, [t_lng], False, False),
                ("println", t_void, [t_dbl], False, False),
                ("println", t_void, [t_bool], False, False),
                ("println", t_void, [t_char], False, False),
                ("print", t_void, [t_obj], False, False),
                ("print", t_void, [t_str], False, False),
                ("print", t_void, [t_int], False, False),
                ("print", t_void, [t_dbl], False, False),
                ("print", t_void, [t_bool], False, False),
                ("printf", TypeInfo("PrintStream"), [t_str, t_obj], False, True),
            ],
        )
        add_builtin_class(
            "System",
            fields=[
                ("out", TypeInfo("PrintStream"), True),
                ("err", TypeInfo("PrintStream"), True),
            ],
            methods=[
                ("exit", t_void, [t_int], True, False),
                ("currentTimeMillis", t_lng, [], True, False),
            ],
        )
        add_builtin_class(
            "Math",
            fields=[("PI", t_dbl, True), ("E", t_dbl, True)],
            methods=[
                ("abs", t_int, [t_int], True, False),
                ("abs", t_dbl, [t_dbl], True, False),
                ("max", t_int, [t_int, t_int], True, False),
                ("max", t_dbl, [t_dbl, t_dbl], True, False),
                ("min", t_int, [t_int, t_int], True, False),
                ("min", t_dbl, [t_dbl, t_dbl], True, False),
                ("pow", t_dbl, [t_dbl, t_dbl], True, False),
                ("sqrt", t_dbl, [t_dbl], True, False),
                ("sin", t_dbl, [t_dbl], True, False),
                ("cos", t_dbl, [t_dbl], True, False),
                ("round", t_lng, [t_dbl], True, False),
                ("floor", t_dbl, [t_dbl], True, False),
                ("ceil", t_dbl, [t_dbl], True, False),
                ("random", t_dbl, [], True, False),
            ],
        )
        add_builtin_class(
            "Exception",
            methods=[("getMessage", t_str, [], False, False)],
            constructors=[[], [t_str]],
        )
        add_builtin_class(
            "RuntimeException",
            superclass="Exception",
            constructors=[[], [t_str]],
        )
        add_builtin_class(
            "Runnable",
            kind="interface",
            superclass=None,
            methods=[("run", t_void, [], False, False)],
        )
        add_builtin_class(
            "List",
            kind="interface",
            superclass=None,
            methods=[
                ("add", t_bool, [t_obj], False, False),
                ("get", t_obj, [t_int], False, False),
                ("size", t_int, [], False, False),
                ("isEmpty", t_bool, [], False, False),
                ("contains", t_bool, [t_obj], False, False),
                ("remove", t_obj, [t_int], False, False),
            ],
        )
        add_builtin_class(
            "ArrayList",
            interfaces=["List"],
            methods=[
                ("add", t_bool, [t_obj], False, False),
                ("get", t_obj, [t_int], False, False),
                ("size", t_int, [], False, False),
                ("isEmpty", t_bool, [], False, False),
                ("contains", t_bool, [t_obj], False, False),
                ("remove", t_obj, [t_int], False, False),
            ],
            constructors=[[], [t_int]],
        )

    # =========================================================================
    # Проход 1: Сбор объявлений и проверка наследования
    # =========================================================================

    def _resolve_type_ref(self, ref: Optional[TypeRef], verify_exists: bool = True) -> TypeInfo:
        if ref is None:
            return TypeInfo.void()
        if ref.is_wildcard:
            return TypeInfo("Object")

        short_name = ref.name.split(".")[-1]
        args = tuple(self._resolve_type_ref(a, verify_exists=False) for a in ref.type_args)
        tinfo = TypeInfo(name=short_name, array_dims=ref.array_dims, type_args=args)

        if verify_exists and short_name != "void" and short_name not in PRIMITIVE_TYPES:
            if short_name not in self.classes and not self._is_type_param_in_scope(short_name):
                self._report_error(f"Unknown type '{ref.name}'", ref.position)
        return tinfo

    def _is_type_param_in_scope(self, name: str) -> bool:
        return hasattr(self, "_active_type_params") and name in self._active_type_params

    def _collect_class(self, decl: ClassDecl, parent_scope: Scope, prefix: str) -> None:
        full_name = f"{prefix}.{decl.name}" if prefix else decl.name
        super_name = decl.superclass.name.split(".")[-1] if decl.superclass else (
            "Object" if decl.kind == "class" else None
        )
        iface_names = [iface.name.split(".")[-1] for iface in decl.interfaces]

        info = ClassInfo(
            name=decl.name,
            kind=decl.kind,
            position=decl.position,
            modifiers=list(decl.modifiers),
            superclass_name=super_name,
            interface_names=iface_names,
        )

        if decl.name in self.classes and not self.classes[decl.name].is_builtin:
            self._report_error(f"Duplicate {decl.kind} declaration '{decl.name}'", decl.position)
        else:
            self.classes[decl.name] = info
            if full_name != decl.name:
                self.classes[full_name] = info

        sym_kind = (
            SymbolKind.INTERFACE if decl.kind == "interface"
            else SymbolKind.ENUM if decl.kind == "enum"
            else SymbolKind.CLASS
        )
        parent_scope.define(Symbol(
            name=decl.name,
            kind=sym_kind,
            type_info=TypeInfo(decl.name),
            position=decl.position,
            modifiers=list(decl.modifiers),
        ))
        self.class_ast_map[id(decl)] = info

        # Значения enum как статические final-поля
        for const in decl.enum_constants:
            if const.name in info.fields:
                self._report_error(f"Duplicate enum constant '{const.name}'", const.position)
            else:
                info.fields[const.name] = Symbol(
                    name=const.name,
                    kind=SymbolKind.FIELD,
                    type_info=TypeInfo(decl.name),
                    position=const.position,
                    is_final=True,
                    is_static=True,
                )

        prev_type_params = getattr(self, "_active_type_params", set())
        self._active_type_params = prev_type_params | set(decl.type_params)

        for member in decl.members:
            if isinstance(member, ClassDecl):
                self._collect_class(member, parent_scope, prefix=full_name)
                info.nested_types[member.name] = self.class_ast_map[id(member)]
            elif isinstance(member, FieldDecl):
                base_type = self._resolve_type_ref(member.var_type, verify_exists=False)
                is_final = "final" in member.modifiers
                is_static = "static" in member.modifiers or decl.kind == "interface"
                for d in member.declarators:
                    ftype = TypeInfo(
                        base_type.name,
                        array_dims=base_type.array_dims + d.array_dims,
                        type_args=base_type.type_args,
                    )
                    if d.name in info.fields:
                        self._report_error(
                            f"Duplicate field '{d.name}' in {decl.kind} '{decl.name}'",
                            d.position,
                        )
                    else:
                        info.fields[d.name] = Symbol(
                            name=d.name,
                            kind=SymbolKind.FIELD,
                            type_info=ftype,
                            position=d.position,
                            modifiers=list(member.modifiers),
                            is_final=is_final,
                            is_static=is_static,
                        )
            elif isinstance(member, MethodDecl):
                m_type_params = self._active_type_params | set(member.type_params)
                saved = self._active_type_params
                self._active_type_params = m_type_params
                param_types = []
                for p in member.params:
                    pt = self._resolve_type_ref(p.param_type, verify_exists=False)
                    param_types.append(TypeInfo(
                        pt.name,
                        array_dims=pt.array_dims + p.array_dims + (1 if p.is_varargs else 0),
                        type_args=pt.type_args,
                    ))
                is_varargs = any(p.is_varargs for p in member.params)

                if member.is_constructor:
                    if member.name != decl.name:
                        self._report_error(
                            f"Constructor name '{member.name}' does not match class '{decl.name}'",
                            member.position,
                        )
                    csym = Symbol(
                        name=member.name,
                        kind=SymbolKind.CONSTRUCTOR,
                        type_info=TypeInfo(decl.name),
                        position=member.position,
                        modifiers=list(member.modifiers),
                        param_types=param_types,
                        is_varargs=is_varargs,
                    )
                    if any(existing.param_types == param_types for existing in info.constructors):
                        self._report_error(
                            f"Duplicate constructor '{csym.signature()}' in '{decl.name}'",
                            member.position,
                        )
                    else:
                        info.constructors.append(csym)
                else:
                    ret_type = self._resolve_type_ref(member.return_type, verify_exists=False)
                    is_static = "static" in member.modifiers
                    msym = Symbol(
                        name=member.name,
                        kind=SymbolKind.METHOD,
                        type_info=ret_type,
                        position=member.position,
                        modifiers=list(member.modifiers),
                        is_static=is_static,
                        param_types=param_types,
                        is_varargs=is_varargs,
                    )
                    existing_overloads = info.methods.setdefault(member.name, [])
                    if any(m.param_types == param_types for m in existing_overloads):
                        self._report_error(
                            f"Duplicate method '{msym.signature()}' in '{decl.name}'",
                            member.position,
                        )
                    else:
                        existing_overloads.append(msym)
                self._active_type_params = saved

        self._active_type_params = prev_type_params

    def _validate_inheritance(self) -> None:
        for cname, cinfo in list(self.classes.items()):
            if cinfo.is_builtin:
                continue
            if cinfo.superclass_name and cinfo.superclass_name not in self.classes:
                self._report_error(
                    f"Unknown superclass '{cinfo.superclass_name}' for '{cname}'",
                    cinfo.position,
                )
            for iface in cinfo.interface_names:
                if iface not in self.classes:
                    self._report_error(
                        f"Unknown interface '{iface}' for '{cname}'",
                        cinfo.position,
                    )
                elif self.classes[iface].kind != "interface":
                    self._report_error(
                        f"'{iface}' is not an interface",
                        cinfo.position,
                    )

            # Проверка циклического наследования
            visited: Set[str] = {cname}
            curr = cinfo.superclass_name
            while curr and curr in self.classes:
                if curr in visited:
                    self._report_error(
                        f"Cyclic inheritance involving '{cname}'",
                        cinfo.position,
                    )
                    break
                visited.add(curr)
                curr = self.classes[curr].superclass_name

    # =========================================================================
    # Проход 2: Анализ классов, методов, инструкций и выражений
    # =========================================================================

    def _analyze_class(self, decl: ClassDecl, parent_scope: Scope) -> None:
        cinfo = self.class_ast_map[id(decl)]
        class_scope = Scope("class", parent=parent_scope, class_info=cinfo)

        # Помещаем все поля (включая унаследованные) и вложенные классы в scope
        for fname, fsym in self._all_fields_in_hierarchy(cinfo).items():
            class_scope.define(fsym)
        for nested_name, nested_info in cinfo.nested_types.items():
            class_scope.define(Symbol(
                name=nested_name,
                kind=SymbolKind.CLASS,
                type_info=TypeInfo(nested_name),
                position=nested_info.position,
            ))

        prev_type_params = getattr(self, "_active_type_params", set())
        self._active_type_params = prev_type_params | set(decl.type_params)

        for member in decl.members:
            if isinstance(member, ClassDecl):
                self._analyze_class(member, class_scope)
            elif isinstance(member, FieldDecl):
                self._analyze_field(member, class_scope)
            elif isinstance(member, InitBlock):
                init_scope = Scope(
                    "init_block",
                    parent=class_scope,
                    is_static_context=member.is_static,
                )
                self._analyze_block(member.body, init_scope, create_scope=False)
            elif isinstance(member, MethodDecl):
                self._analyze_method(member, class_scope)

        self._active_type_params = prev_type_params

    def _analyze_field(self, field_decl: FieldDecl, class_scope: Scope) -> None:
        base_type = self._resolve_type_ref(field_decl.var_type)
        is_static = "static" in field_decl.modifiers
        init_scope = Scope("init_block", parent=class_scope, is_static_context=is_static)
        for declarator in field_decl.declarators:
            target_type = TypeInfo(
                base_type.name,
                array_dims=base_type.array_dims + declarator.array_dims,
                type_args=base_type.type_args,
            )
            if declarator.initializer is not None:
                init_type = self._analyze_initializer(
                    declarator.initializer, target_type, init_scope
                )
                self._check_assignable_types(
                    target_type, init_type, declarator.position,
                    f"field '{declarator.name}'",
                )

    def _analyze_method(self, method: MethodDecl, class_scope: Scope) -> None:
        prev_type_params = getattr(self, "_active_type_params", set())
        self._active_type_params = prev_type_params | set(method.type_params)

        ret_type = TypeInfo.void() if method.is_constructor else self._resolve_type_ref(method.return_type)
        is_static = "static" in method.modifiers
        method_scope = Scope(
            "method",
            parent=class_scope,
            return_type=ret_type,
            is_static_context=is_static,
        )

        for param in method.params:
            ptype = self._resolve_type_ref(param.param_type)
            full_ptype = TypeInfo(
                ptype.name,
                array_dims=ptype.array_dims + param.array_dims + (1 if param.is_varargs else 0),
                type_args=ptype.type_args,
            )
            psym = Symbol(
                name=param.name,
                kind=SymbolKind.PARAMETER,
                type_info=full_ptype,
                position=param.position,
                is_final=param.is_final,
            )
            if not method_scope.define(psym):
                self._report_error(
                    f"Duplicate parameter '{param.name}' in '{method.name}'",
                    param.position,
                )

        if method.body is not None:
            self._analyze_block(method.body, method_scope, create_scope=False)
            if not method.is_constructor and not ret_type.is_void():
                if not self._definitely_returns(method.body):
                    self._report_error(
                        f"Missing return statement in method '{method.name}' returning {ret_type}",
                        method.position,
                    )

        self._active_type_params = prev_type_params

    # =========================================================================
    # Анализ инструкций
    # =========================================================================

    def _analyze_block(self, block: BlockStmt, parent_scope: Scope, create_scope: bool = True) -> None:
        scope = Scope("block", parent=parent_scope) if create_scope else parent_scope
        for stmt in block.statements:
            self._analyze_statement(stmt, scope)

    def _analyze_statement(self, stmt: Stmt, scope: Scope) -> None:
        if isinstance(stmt, EmptyStmt):
            return
        if isinstance(stmt, BlockStmt):
            self._analyze_block(stmt, scope, create_scope=True)
            return
        if isinstance(stmt, VarDeclStmt):
            self._analyze_var_decl(stmt, scope)
            return
        if isinstance(stmt, ExprStmt):
            self._analyze_expr(stmt.expression, scope)
            return
        if isinstance(stmt, IfStmt):
            cond_type = self._analyze_expr(stmt.condition, scope)
            self._require_boolean(cond_type, stmt.condition.position, "if condition")
            self._analyze_statement(stmt.then_branch, scope)
            if stmt.else_branch is not None:
                self._analyze_statement(stmt.else_branch, scope)
            return
        if isinstance(stmt, WhileStmt):
            cond_type = self._analyze_expr(stmt.condition, scope)
            self._require_boolean(cond_type, stmt.condition.position, "while condition")
            loop_scope = Scope("loop", parent=scope)
            self._analyze_statement(stmt.body, loop_scope)
            return
        if isinstance(stmt, DoWhileStmt):
            loop_scope = Scope("loop", parent=scope)
            self._analyze_statement(stmt.body, loop_scope)
            cond_type = self._analyze_expr(stmt.condition, scope)
            self._require_boolean(cond_type, stmt.condition.position, "do-while condition")
            return
        if isinstance(stmt, ForStmt):
            for_scope = Scope("loop", parent=scope)
            if isinstance(stmt.init, VarDeclStmt):
                self._analyze_var_decl(stmt.init, for_scope)
            elif isinstance(stmt.init, list):
                for expr in stmt.init:
                    self._analyze_expr(expr, for_scope)
            if stmt.condition is not None:
                cond_type = self._analyze_expr(stmt.condition, for_scope)
                self._require_boolean(cond_type, stmt.condition.position, "for condition")
            for upd in stmt.update:
                self._analyze_expr(upd, for_scope)
            self._analyze_statement(stmt.body, for_scope)
            return
        if isinstance(stmt, ForEachStmt):
            for_scope = Scope("loop", parent=scope)
            var_type = self._resolve_type_ref(stmt.var_type)
            iter_type = self._analyze_expr(stmt.iterable, scope)
            if not iter_type.is_unknown():
                if iter_type.is_array():
                    elem_type = iter_type.element_type()
                    self._check_assignable_types(
                        var_type, elem_type, stmt.position, "for-each variable"
                    )
                elif iter_type.name not in ("List", "ArrayList", "Iterable"):
                    self._report_error(
                        f"Type '{iter_type}' is not iterable in for-each loop",
                        stmt.iterable.position,
                    )
            sym = Symbol(
                name=stmt.var_name,
                kind=SymbolKind.LOCAL_VAR,
                type_info=var_type,
                position=stmt.position,
                is_final=stmt.is_final,
            )
            if for_scope.lookup_in_method_chain(stmt.var_name) is not None:
                self._report_error(f"Duplicate local variable '{stmt.var_name}'", stmt.position)
            else:
                for_scope.define(sym)
            self._analyze_statement(stmt.body, for_scope)
            return
        if isinstance(stmt, SwitchStmt):
            sel_type = self._analyze_expr(stmt.expression, scope)
            if not sel_type.is_unknown():
                valid_switch = (
                    (sel_type.is_integral() and sel_type.name != "long")
                    or sel_type.is_string()
                    or (sel_type.name in self.classes and self.classes[sel_type.name].kind == "enum")
                )
                if not valid_switch:
                    self._report_error(
                        f"Cannot switch on a value of type '{sel_type}'",
                        stmt.expression.position,
                    )
            switch_scope = Scope("switch", parent=scope)
            for case in stmt.cases:
                for label in case.labels:
                    if label is not None:
                        label_type = self._analyze_expr(label, switch_scope)
                        self._check_assignable_types(
                            sel_type, label_type, label.position, "switch case label"
                        )
                for s in case.statements:
                    self._analyze_statement(s, switch_scope)
            return
        if isinstance(stmt, ReturnStmt):
            expected = scope.enclosing_return_type()
            if expected is None:
                return
            if expected.is_void():
                if stmt.value is not None:
                    self._analyze_expr(stmt.value, scope)
                    self._report_error(
                        "Cannot return a value from a void method or constructor",
                        stmt.position,
                    )
            else:
                if stmt.value is None:
                    self._report_error(
                        f"Return statement must return a value of type '{expected}'",
                        stmt.position,
                    )
                else:
                    actual = self._analyze_expr(stmt.value, scope)
                    self._check_assignable_types(
                        expected, actual, stmt.value.position, "return value"
                    )
            return
        if isinstance(stmt, BreakStmt):
            if not scope.in_loop() and not scope.in_switch():
                self._report_error("'break' outside switch or loop", stmt.position)
            return
        if isinstance(stmt, ContinueStmt):
            if not scope.in_loop():
                self._report_error("'continue' outside of loop", stmt.position)
            return
        if isinstance(stmt, ThrowStmt):
            ex_type = self._analyze_expr(stmt.expression, scope)
            if not ex_type.is_unknown() and not ex_type.is_reference():
                self._report_error(
                    f"Cannot throw value of primitive type '{ex_type}'",
                    stmt.expression.position,
                )
            return
        if isinstance(stmt, TryStmt):
            try_scope = Scope("block", parent=scope)
            for res in stmt.resources:
                self._analyze_var_decl(res, try_scope)
            self._analyze_block(stmt.try_block, try_scope, create_scope=False)
            for catch in stmt.catches:
                catch_scope = Scope("block", parent=scope)
                ex_t = self._resolve_type_ref(catch.exception_types[0])
                for extra in catch.exception_types[1:]:
                    self._resolve_type_ref(extra)
                catch_scope.define(Symbol(
                    name=catch.var_name,
                    kind=SymbolKind.PARAMETER,
                    type_info=ex_t,
                    position=catch.position,
                ))
                self._analyze_block(catch.body, catch_scope, create_scope=False)
            if stmt.finally_block is not None:
                self._analyze_block(stmt.finally_block, scope, create_scope=True)
            return
        if isinstance(stmt, AssertStmt):
            cond_type = self._analyze_expr(stmt.condition, scope)
            self._require_boolean(cond_type, stmt.condition.position, "assert condition")
            if stmt.message is not None:
                self._analyze_expr(stmt.message, scope)
            return
        if isinstance(stmt, SynchronizedStmt):
            lock_type = self._analyze_expr(stmt.lock, scope)
            if not lock_type.is_unknown() and not lock_type.is_reference():
                self._report_error(
                    f"Synchronized lock must be a reference type, got '{lock_type}'",
                    stmt.lock.position,
                )
            self._analyze_block(stmt.body, scope, create_scope=True)

    def _analyze_var_decl(self, decl: VarDeclStmt, scope: Scope) -> None:
        base_type = self._resolve_type_ref(decl.var_type)
        for declarator in decl.declarators:
            var_type = TypeInfo(
                base_type.name,
                array_dims=base_type.array_dims + declarator.array_dims,
                type_args=base_type.type_args,
            )
            if declarator.initializer is not None:
                init_type = self._analyze_initializer(declarator.initializer, var_type, scope)
                self._check_assignable_types(
                    var_type, init_type, declarator.position,
                    f"variable '{declarator.name}'",
                )
            if scope.lookup_in_method_chain(declarator.name) is not None:
                self._report_error(
                    f"Duplicate local variable '{declarator.name}'",
                    declarator.position,
                )
            else:
                scope.define(Symbol(
                    name=declarator.name,
                    kind=SymbolKind.LOCAL_VAR,
                    type_info=var_type,
                    position=declarator.position,
                    is_final=decl.is_final,
                ))

    def _analyze_initializer(self, init: Expr, expected_type: TypeInfo, scope: Scope) -> TypeInfo:
        if isinstance(init, ArrayInitExpr):
            if not expected_type.is_array():
                self._report_error(
                    f"Array initializer is not valid for non-array type '{expected_type}'",
                    init.position,
                )
                init.resolved_type = TypeInfo.unknown()
                return init.resolved_type
            elem_expected = expected_type.element_type()
            for elem in init.elements:
                elem_actual = self._analyze_initializer(elem, elem_expected, scope)
                self._check_assignable_types(
                    elem_expected, elem_actual, elem.position, "array element"
                )
            init.resolved_type = expected_type
            return expected_type
        return self._analyze_expr(init, scope)

    # =========================================================================
    # Анализ выражений и вывод типов
    # =========================================================================

    def _analyze_expr(self, expr: Expr, scope: Scope) -> TypeInfo:
        result = self._infer_expr_type(expr, scope)
        expr.resolved_type = result
        return result

    def _infer_expr_type(self, expr: Expr, scope: Scope) -> TypeInfo:
        if isinstance(expr, LiteralExpr):
            if expr.literal_type == "string":
                return TypeInfo("String")
            if expr.literal_type == "null":
                return TypeInfo.null()
            return TypeInfo(expr.literal_type)

        if isinstance(expr, ThisExpr):
            cinfo = scope.enclosing_class()
            if cinfo is None:
                self._report_error("'this' cannot be used outside of a class", expr.position)
                return TypeInfo.unknown()
            if scope.is_static():
                self._report_error("Cannot use 'this' in a static context", expr.position)
            return TypeInfo(cinfo.name)

        if isinstance(expr, SuperExpr):
            cinfo = scope.enclosing_class()
            if cinfo is None or not cinfo.superclass_name:
                self._report_error("'super' has no enclosing superclass", expr.position)
                return TypeInfo.unknown()
            if scope.is_static():
                self._report_error("Cannot use 'super' in a static context", expr.position)
            return TypeInfo(cinfo.superclass_name)

        if isinstance(expr, IdentifierExpr):
            sym = scope.lookup(expr.name)
            if sym is None:
                self._report_error(f"Undeclared identifier '{expr.name}'", expr.position)
                return TypeInfo.unknown()
            if sym.kind == SymbolKind.FIELD and not sym.is_static and scope.is_static():
                self._report_error(
                    f"Cannot reference non-static field '{expr.name}' from a static context",
                    expr.position,
                )
            return sym.type_info

        if isinstance(expr, AssignExpr):
            return self._analyze_assign_expr(expr, scope)

        if isinstance(expr, BinaryExpr):
            return self._analyze_binary_expr(expr, scope)

        if isinstance(expr, UnaryExpr):
            return self._analyze_unary_expr(expr, scope)

        if isinstance(expr, TernaryExpr):
            cond_type = self._analyze_expr(expr.condition, scope)
            self._require_boolean(cond_type, expr.condition.position, "ternary condition")
            t_then = self._analyze_expr(expr.then_expr, scope)
            t_else = self._analyze_expr(expr.else_expr, scope)
            return self._unify_types(t_then, t_else, expr.position)

        if isinstance(expr, MemberAccessExpr):
            return self._analyze_member_access(expr, scope)

        if isinstance(expr, CallExpr):
            return self._analyze_call_expr(expr, scope)

        if isinstance(expr, IndexAccessExpr):
            arr_type = self._analyze_expr(expr.array, scope)
            idx_type = self._analyze_expr(expr.index, scope)
            if not idx_type.is_unknown() and not (idx_type.is_integral() and idx_type.name != "long"):
                self._report_error(
                    f"Array index must be an int-compatible type, got '{idx_type}'",
                    expr.index.position,
                )
            if arr_type.is_unknown():
                return TypeInfo.unknown()
            if not arr_type.is_array():
                self._report_error(
                    f"Type '{arr_type}' is not an array and cannot be indexed",
                    expr.position,
                )
                return TypeInfo.unknown()
            return arr_type.element_type()

        if isinstance(expr, NewObjectExpr):
            target = self._resolve_type_ref(expr.type_ref)
            arg_types = [self._analyze_expr(a, scope) for a in expr.arguments]
            cinfo = self.classes.get(target.name)
            if cinfo is not None:
                if cinfo.constructors:
                    self._check_callable_overloads(
                        cinfo.constructors, arg_types, expr.position, f"constructor '{target.name}'"
                    )
                elif arg_types and not cinfo.is_builtin:
                    args_str = ", ".join(str(a) for a in arg_types)
                    self._report_error(
                        f"No matching overload for constructor '{target.name}'({args_str})",
                        expr.position,
                    )
            return target

        if isinstance(expr, NewArrayExpr):
            elem_type = self._resolve_type_ref(expr.element_type)
            for dim in expr.dimensions:
                if dim is not None:
                    dim_type = self._analyze_expr(dim, scope)
                    if not dim_type.is_unknown() and not (dim_type.is_integral() and dim_type.name != "long"):
                        self._report_error(
                            f"Array dimension must be int-compatible, got '{dim_type}'",
                            dim.position,
                        )
            result_type = TypeInfo(
                elem_type.name,
                array_dims=elem_type.array_dims + len(expr.dimensions),
                type_args=elem_type.type_args,
            )
            if expr.initializer is not None:
                self._analyze_initializer(expr.initializer, result_type, scope)
            return result_type

        if isinstance(expr, CastExpr):
            target = self._resolve_type_ref(expr.target_type)
            src_type = self._analyze_expr(expr.expression, scope)
            if not src_type.is_unknown() and not target.is_unknown():
                if (target.is_boolean() and src_type.is_numeric()) or (
                    target.is_numeric() and src_type.is_boolean()
                ):
                    self._report_error(
                        f"Inconvertible types: cannot cast '{src_type}' to '{target}'",
                        expr.position,
                    )
            return target

        if isinstance(expr, InstanceOfExpr):
            lhs_type = self._analyze_expr(expr.expression, scope)
            self._resolve_type_ref(expr.target_type)
            if not lhs_type.is_unknown() and not lhs_type.is_reference():
                self._report_error(
                    f"Left operand of instanceof must be a reference type, got '{lhs_type}'",
                    expr.position,
                )
            return TypeInfo("boolean")

        if isinstance(expr, ArrayInitExpr):
            for el in expr.elements:
                self._analyze_expr(el, scope)
            return TypeInfo.unknown()

        return TypeInfo.unknown()

    def _analyze_assign_expr(self, expr: AssignExpr, scope: Scope) -> TypeInfo:
        target_type = self._analyze_expr(expr.target, scope)
        value_type = self._analyze_expr(expr.value, scope)

        # Проверка lvalue и неизменяемости final
        if not isinstance(expr.target, (IdentifierExpr, MemberAccessExpr, IndexAccessExpr)):
            self._report_error("Left-hand side of assignment must be a variable", expr.target.position)
        elif isinstance(expr.target, IdentifierExpr):
            sym = scope.lookup(expr.target.name)
            if sym is not None and sym.is_final:
                self._report_error(
                    f"Cannot assign a value to final variable '{expr.target.name}'",
                    expr.position,
                )
        elif isinstance(expr.target, MemberAccessExpr):
            obj_type = expr.target.obj.resolved_type
            if isinstance(obj_type, TypeInfo) and obj_type.name in self.classes:
                fsym = self._lookup_field(self.classes[obj_type.name], expr.target.member)
                if fsym is not None and fsym.is_final:
                    self._report_error(
                        f"Cannot assign a value to final field '{expr.target.member}'",
                        expr.position,
                    )

        if expr.operator == "=":
            self._check_assignable_types(target_type, value_type, expr.position, "assignment")
        else:
            # Составное присваивание: +=, -=, ...
            base_op = expr.operator[:-1]
            res = self._check_binary_op_types(base_op, target_type, value_type, expr.position)
            self._check_assignable_types(target_type, res, expr.position, "compound assignment")
        return target_type

    def _analyze_binary_expr(self, expr: BinaryExpr, scope: Scope) -> TypeInfo:
        left_type = self._analyze_expr(expr.left, scope)
        right_type = self._analyze_expr(expr.right, scope)
        return self._check_binary_op_types(expr.operator, left_type, right_type, expr.position)

    def _check_binary_op_types(
        self, op: str, left: TypeInfo, right: TypeInfo, pos: Position
    ) -> TypeInfo:
        if left.is_unknown() or right.is_unknown():
            if op in ("<", "<=", ">", ">=", "==", "!=", "&&", "||"):
                return TypeInfo("boolean")
            return TypeInfo.unknown()

        if op == "+" and (left.is_string() or right.is_string()):
            return TypeInfo("String")

        if op in ("+", "-", "*", "/", "%"):
            if left.is_numeric() and right.is_numeric():
                return self._numeric_promote(left, right)
            self._report_error(
                f"Operator '{op}' cannot be applied to '{left}' and '{right}'", pos
            )
            return TypeInfo.unknown()

        if op in ("<<", ">>", ">>>"):
            if left.is_integral() and right.is_integral():
                return TypeInfo("long") if left.name == "long" else TypeInfo("int")
            self._report_error(
                f"Operator '{op}' requires integral operands, got '{left}' and '{right}'", pos
            )
            return TypeInfo.unknown()

        if op in ("&", "|", "^"):
            if left.is_boolean() and right.is_boolean():
                return TypeInfo("boolean")
            if left.is_integral() and right.is_integral():
                return self._numeric_promote(left, right)
            self._report_error(
                f"Operator '{op}' cannot be applied to '{left}' and '{right}'", pos
            )
            return TypeInfo.unknown()

        if op in ("<", "<=", ">", ">="):
            if not (left.is_numeric() and right.is_numeric()):
                self._report_error(
                    f"Operator '{op}' requires numeric operands, got '{left}' and '{right}'", pos
                )
            return TypeInfo("boolean")

        if op in ("==", "!="):
            valid = (
                (left.is_numeric() and right.is_numeric())
                or (left.is_boolean() and right.is_boolean())
                or (left.is_reference() and right.is_reference())
            )
            if not valid:
                self._report_error(
                    f"Operator '{op}' cannot compare '{left}' and '{right}'", pos
                )
            return TypeInfo("boolean")

        if op in ("&&", "||"):
            if not left.is_boolean() or not right.is_boolean():
                self._report_error(
                    f"Operator '{op}' requires boolean operands, got '{left}' and '{right}'", pos
                )
            return TypeInfo("boolean")

        return TypeInfo.unknown()

    def _analyze_unary_expr(self, expr: UnaryExpr, scope: Scope) -> TypeInfo:
        op_type = self._analyze_expr(expr.operand, scope)
        if expr.operator in ("++", "--"):
            if not isinstance(expr.operand, (IdentifierExpr, MemberAccessExpr, IndexAccessExpr)):
                self._report_error(f"Invalid operand for '{expr.operator}'", expr.position)
            elif isinstance(expr.operand, IdentifierExpr):
                sym = scope.lookup(expr.operand.name)
                if sym is not None and sym.is_final:
                    self._report_error(
                        f"Cannot modify final variable '{expr.operand.name}'",
                        expr.position,
                    )
            if not op_type.is_unknown() and not op_type.is_numeric():
                self._report_error(
                    f"Operator '{expr.operator}' requires numeric operand, got '{op_type}'",
                    expr.position,
                )
            return op_type

        if expr.operator == "!":
            self._require_boolean(op_type, expr.position, "logical '!'")
            return TypeInfo("boolean")

        if expr.operator == "~":
            if not op_type.is_unknown() and not op_type.is_integral():
                self._report_error(
                    f"Operator '~' requires integral operand, got '{op_type}'",
                    expr.position,
                )
                return TypeInfo.unknown()
            return TypeInfo("int") if op_type.name in ("byte", "short", "char") else op_type

        if expr.operator in ("+", "-"):
            if not op_type.is_unknown() and not op_type.is_numeric():
                self._report_error(
                    f"Unary '{expr.operator}' requires numeric operand, got '{op_type}'",
                    expr.position,
                )
                return TypeInfo.unknown()
            return TypeInfo("int") if op_type.name in ("byte", "short", "char") else op_type

        return op_type

    def _analyze_member_access(self, expr: MemberAccessExpr, scope: Scope) -> TypeInfo:
        obj_type = self._analyze_expr(expr.obj, scope)
        if expr.member == "class":
            return TypeInfo("Object")
        if obj_type.is_unknown():
            return TypeInfo.unknown()

        if obj_type.is_array():
            if expr.member == "length":
                return TypeInfo("int")
            self._report_error(f"Array has no field '{expr.member}'", expr.position)
            return TypeInfo.unknown()

        cinfo = self.classes.get(obj_type.name)
        if cinfo is None:
            return TypeInfo.unknown()

        if expr.member == "this":
            return TypeInfo(cinfo.name)

        # Вложенный тип
        if expr.member in cinfo.nested_types:
            return TypeInfo(cinfo.nested_types[expr.member].name)

        fsym = self._lookup_field(cinfo, expr.member)
        if fsym is None:
            self._report_error(
                f"Field '{expr.member}' not found in '{cinfo.name}'", expr.position
            )
            return TypeInfo.unknown()

        # Проверка доступа через имя класса (только static)
        if isinstance(expr.obj, IdentifierExpr):
            target_sym = scope.lookup(expr.obj.name)
            if (
                target_sym is not None
                and target_sym.kind in (SymbolKind.CLASS, SymbolKind.INTERFACE, SymbolKind.ENUM)
                and not fsym.is_static
            ):
                self._report_error(
                    f"Non-static field '{expr.member}' cannot be referenced from static context",
                    expr.position,
                )
        return fsym.type_info

    def _analyze_call_expr(self, expr: CallExpr, scope: Scope) -> TypeInfo:
        arg_types = [self._analyze_expr(a, scope) for a in expr.arguments]

        if isinstance(expr.callee, IdentifierExpr):
            mname = expr.callee.name
            cinfo = scope.enclosing_class()
            if cinfo is None:
                self._report_error(f"Undeclared method '{mname}'", expr.position)
                return TypeInfo.unknown()
            overloads = self._lookup_methods(cinfo, mname)
            if not overloads:
                self._report_error(
                    f"Method '{mname}' not found in '{cinfo.name}'", expr.position
                )
                return TypeInfo.unknown()
            matched = self._check_callable_overloads(
                overloads, arg_types, expr.position, f"method '{mname}'"
            )
            if matched is not None:
                if not matched.is_static and scope.is_static():
                    self._report_error(
                        f"Cannot call non-static method '{mname}' from a static context",
                        expr.position,
                    )
                expr.callee.resolved_type = matched.type_info
                return matched.type_info
            return overloads[0].type_info

        if isinstance(expr.callee, MemberAccessExpr):
            obj_type = self._analyze_expr(expr.callee.obj, scope)
            mname = expr.callee.member
            if obj_type.is_unknown():
                return TypeInfo.unknown()
            cinfo = self.classes.get(obj_type.name)
            if cinfo is None:
                return TypeInfo.unknown()
            overloads = self._lookup_methods(cinfo, mname)
            if not overloads:
                self._report_error(
                    f"Method '{mname}' not found in '{cinfo.name}'", expr.position
                )
                return TypeInfo.unknown()
            matched = self._check_callable_overloads(
                overloads, arg_types, expr.position, f"method '{cinfo.name}.{mname}'"
            )
            if matched is not None:
                if isinstance(expr.callee.obj, IdentifierExpr):
                    target_sym = scope.lookup(expr.callee.obj.name)
                    if (
                        target_sym is not None
                        and target_sym.kind in (SymbolKind.CLASS, SymbolKind.INTERFACE, SymbolKind.ENUM)
                        and not matched.is_static
                    ):
                        self._report_error(
                            f"Non-static method '{mname}' cannot be referenced from static context",
                            expr.position,
                        )
                expr.callee.resolved_type = matched.type_info
                return matched.type_info
            return overloads[0].type_info

        # Вызов на произвольном выражении (например, this() или super())
        self._analyze_expr(expr.callee, scope)
        return TypeInfo.unknown()

    # =========================================================================
    # Вспомогательные методы: иерархия, совместимость типов, return-пути
    # =========================================================================

    def _all_fields_in_hierarchy(self, cinfo: ClassInfo) -> Dict[str, Symbol]:
        result: Dict[str, Symbol] = {}
        visited: Set[str] = set()
        curr: Optional[ClassInfo] = cinfo
        chain: List[ClassInfo] = []
        while curr is not None and curr.name not in visited:
            visited.add(curr.name)
            chain.append(curr)
            curr = self.classes.get(curr.superclass_name) if curr.superclass_name else None
        for cls in reversed(chain):
            result.update(cls.fields)
        return result

    def _lookup_field(self, cinfo: ClassInfo, name: str) -> Optional[Symbol]:
        visited: Set[str] = set()
        queue: List[ClassInfo] = [cinfo]
        while queue:
            curr = queue.pop(0)
            if curr.name in visited:
                continue
            visited.add(curr.name)
            if name in curr.fields:
                return curr.fields[name]
            if curr.superclass_name and curr.superclass_name in self.classes:
                queue.append(self.classes[curr.superclass_name])
            for iface in curr.interface_names:
                if iface in self.classes:
                    queue.append(self.classes[iface])
        return None

    def _lookup_methods(self, cinfo: ClassInfo, name: str) -> List[Symbol]:
        overloads: List[Symbol] = []
        visited: Set[str] = set()
        queue: List[ClassInfo] = [cinfo]
        while queue:
            curr = queue.pop(0)
            if curr.name in visited:
                continue
            visited.add(curr.name)
            if name in curr.methods:
                overloads.extend(curr.methods[name])
            if curr.superclass_name and curr.superclass_name in self.classes:
                queue.append(self.classes[curr.superclass_name])
            for iface in curr.interface_names:
                if iface in self.classes:
                    queue.append(self.classes[iface])
        return overloads

    def _check_callable_overloads(
        self,
        candidates: List[Symbol],
        arg_types: List[TypeInfo],
        pos: Position,
        label: str,
    ) -> Optional[Symbol]:
        # Сначала точное совпадение, затем совместимое с приведением, затем varargs
        for sym in candidates:
            if not sym.is_varargs and len(sym.param_types) == len(arg_types):
                if all(self._is_exact_same(p, a) for p, a in zip(sym.param_types, arg_types)):
                    return sym
        for sym in candidates:
            if not sym.is_varargs and len(sym.param_types) == len(arg_types):
                if all(self._is_assignable(p, a) for p, a in zip(sym.param_types, arg_types)):
                    return sym
        for sym in candidates:
            if sym.is_varargs and len(arg_types) >= len(sym.param_types) - 1:
                fixed = sym.param_types[:-1]
                var_elem = sym.param_types[-1].element_type()
                if all(self._is_assignable(p, a) for p, a in zip(fixed, arg_types)):
                    if all(self._is_assignable(var_elem, a) for a in arg_types[len(fixed):]):
                        return sym

        args_str = ", ".join(str(a) for a in arg_types)
        self._report_error(f"No matching overload for {label}({args_str})", pos)
        return None

    def _is_exact_same(self, a: TypeInfo, b: TypeInfo) -> bool:
        return a.name == b.name and a.array_dims == b.array_dims

    def _is_assignable(self, target: TypeInfo, source: TypeInfo) -> bool:
        if target.is_unknown() or source.is_unknown():
            return True
        if self._is_exact_same(target, source):
            return True
        if source.is_null():
            return target.is_reference()
        if target.is_numeric() and source.is_numeric():
            if source.name == "char":
                return WIDENING_RANK.get(target.name, 0) >= WIDENING_RANK["int"]
            if target.name == "char":
                return False
            return WIDENING_RANK.get(target.name, 0) >= WIDENING_RANK.get(source.name, 99)
        if target.is_reference() and source.is_reference():
            if target.name == "Object" and target.array_dims == 0:
                return True
            if target.array_dims != source.array_dims:
                return False
            if target.array_dims > 0:
                return target.name == source.name
            return self._is_subtype(source.name, target.name)
        return False

    def _is_subtype(self, sub_name: str, super_name: str) -> bool:
        if sub_name == super_name or super_name == "Object":
            return True
        visited: Set[str] = set()
        queue: List[str] = [sub_name]
        while queue:
            curr = queue.pop(0)
            if curr in visited:
                continue
            visited.add(curr)
            cinfo = self.classes.get(curr)
            if cinfo is None:
                continue
            if cinfo.superclass_name:
                if cinfo.superclass_name == super_name:
                    return True
                queue.append(cinfo.superclass_name)
            for iface in cinfo.interface_names:
                if iface == super_name:
                    return True
                queue.append(iface)
        return False

    def _check_assignable_types(
        self, target: TypeInfo, source: TypeInfo, pos: Position, context: str
    ) -> None:
        if not self._is_assignable(target, source):
            self._report_error(
                f"Incompatible types in {context}: expected '{target}', got '{source}'",
                pos,
            )

    def _require_boolean(self, actual: TypeInfo, pos: Position, context: str) -> None:
        if not actual.is_unknown() and not actual.is_boolean():
            self._report_error(
                f"Expected boolean in {context}, got '{actual}'",
                pos,
            )

    def _numeric_promote(self, a: TypeInfo, b: TypeInfo) -> TypeInfo:
        if "double" in (a.name, b.name):
            return TypeInfo("double")
        if "float" in (a.name, b.name):
            return TypeInfo("float")
        if "long" in (a.name, b.name):
            return TypeInfo("long")
        return TypeInfo("int")

    def _unify_types(self, a: TypeInfo, b: TypeInfo, pos: Position) -> TypeInfo:
        if a.is_unknown() or b.is_unknown():
            return TypeInfo.unknown()
        if self._is_assignable(a, b):
            return a
        if self._is_assignable(b, a):
            return b
        if a.is_numeric() and b.is_numeric():
            return self._numeric_promote(a, b)
        self._report_error(f"Incompatible branch types '{a}' and '{b}'", pos)
        return TypeInfo.unknown()

    def _definitely_returns(self, stmt: Stmt) -> bool:
        if isinstance(stmt, (ReturnStmt, ThrowStmt)):
            return True
        if isinstance(stmt, BlockStmt):
            return any(self._definitely_returns(s) for s in stmt.statements)
        if isinstance(stmt, IfStmt):
            return (
                stmt.else_branch is not None
                and self._definitely_returns(stmt.then_branch)
                and self._definitely_returns(stmt.else_branch)
            )
        if isinstance(stmt, TryStmt):
            if self._definitely_returns(stmt.try_block) and all(
                self._definitely_returns(c.body) for c in stmt.catches
            ):
                return True
            if stmt.finally_block is not None and self._definitely_returns(stmt.finally_block):
                return True
        return False
