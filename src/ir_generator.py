"""
Генератор промежуточного представления (IR Generator) — Этап 4 транслятора.

Преобразует типизированный AST и таблицу символов из этапа 3 (SemanticResult)
в нормализованный IRProgram, готовый для генерации кода Python на этапе 5.
"""

from typing import Dict, List, Optional, Set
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
    UnaryExpr,
    VarDeclStmt,
    WhileStmt,
)
from src.ir_nodes import (
    IRArrayAccess,
    IRArrayLiteral,
    IRAssert,
    IRAssign,
    IRBinaryOp,
    IRBreak,
    IRCall,
    IRCast,
    IRCatch,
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
    IRParam,
    IRProgram,
    IRReturn,
    IRStmt,
    IRSuper,
    IRSwitch,
    IRSwitchCase,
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
from src.semantic import INTEGRAL_TYPES, ClassInfo, SemanticResult, Symbol, TypeInfo


class IRGenerator:
    """Преобразователь типизированного AST в промежуточное представление IR."""

    def __init__(self, semantic_result: SemanticResult):
        self.semantic = semantic_result
        self.classes: Dict[str, ClassInfo] = semantic_result.classes
        self._temp_counter: int = 0
        self._local_stack: List[Dict[str, str]] = []
        self._current_class: Optional[ClassInfo] = None
        self._entry_class: Optional[str] = None

    def generate(self) -> IRProgram:
        """Сгенерировать IRProgram из SemanticResult."""
        program: Program = self.semantic.ast
        self._entry_class = None

        ir_classes = [self._lower_class(cls_decl) for cls_decl in program.declarations]
        pkg = program.package_decl.name if program.package_decl else None
        imports = [
            f"{imp.path}.*" if imp.is_wildcard else imp.path
            for imp in program.imports
        ]

        return IRProgram(
            package_name=pkg,
            imports=imports,
            classes=ir_classes,
            entry_class=self._entry_class,
        )

    # =========================================================================
    # Классы, поля, методы
    # =========================================================================

    def _lower_class(self, decl: ClassDecl) -> IRClass:
        cinfo = self.classes.get(decl.name)
        prev_class = self._current_class
        self._current_class = cinfo

        ir_fields: List[IRField] = []
        ir_methods: List[IRMethod] = []
        static_init: List[IRStmt] = []
        nested_classes: List[IRClass] = []

        super_name = decl.superclass.name.split(".")[-1] if decl.superclass else None
        interfaces = [i.name.split(".")[-1] for i in decl.interfaces]
        enum_constants = [c.name for c in decl.enum_constants]

        for member in decl.members:
            if isinstance(member, ClassDecl):
                nested_classes.append(self._lower_class(member))
            elif isinstance(member, FieldDecl):
                is_static = "static" in member.modifiers or decl.kind == "interface"
                is_final = "final" in member.modifiers
                base_type = member.var_type.format_type()
                for d in member.declarators:
                    ftype = base_type + "[]" * d.array_dims
                    init_expr = None
                    if d.initializer is not None:
                        pre: List[IRStmt] = []
                        init_expr = self._lower_expr(d.initializer, pre)
                        if pre and is_static:
                            static_init.extend(pre)
                    ir_fields.append(IRField(
                        name=d.name,
                        field_type=ftype,
                        is_static=is_static,
                        is_final=is_final,
                        initializer=init_expr,
                    ))
            elif isinstance(member, InitBlock):
                if member.is_static:
                    static_init.extend(self._lower_block(member.body))
            elif isinstance(member, MethodDecl):
                ir_method = self._lower_method(member, cinfo)
                ir_methods.append(ir_method)
                if (
                    member.name == "main"
                    and ir_method.is_static
                    and ir_method.return_type == "void"
                    and len(ir_method.params) == 1
                ):
                    self._entry_class = decl.name

        self._current_class = prev_class
        return IRClass(
            name=decl.name,
            kind=decl.kind,
            superclass=super_name,
            interfaces=interfaces,
            enum_constants=enum_constants,
            fields=ir_fields,
            methods=ir_methods,
            static_init=static_init,
            nested_classes=nested_classes,
        )

    def _lower_method(self, method: MethodDecl, cinfo: Optional[ClassInfo]) -> IRMethod:
        self._temp_counter = 0
        self._local_stack = [{}]

        params: List[IRParam] = []
        param_type_names: List[str] = []
        for p in method.params:
            ptype = p.param_type.format_type() + "[]" * (p.array_dims + (1 if p.is_varargs else 0))
            params.append(IRParam(name=p.name, param_type=ptype, is_varargs=p.is_varargs))
            param_type_names.append(ptype)
            self._local_stack[-1][p.name] = ptype

        ret_type = "void" if method.is_constructor or method.return_type is None else method.return_type.format_type()
        is_static = "static" in method.modifiers
        is_abstract = "abstract" in method.modifiers or method.body is None

        ir_name = self._compute_ir_method_name(
            cinfo, method.name, param_type_names, method.is_constructor
        )
        body = self._lower_block(method.body) if method.body is not None else []
        self._local_stack.pop()

        return IRMethod(
            name=method.name,
            ir_name=ir_name,
            params=params,
            return_type=ret_type,
            is_static=is_static,
            is_constructor=method.is_constructor,
            is_abstract=is_abstract,
            body=body,
        )

    def _compute_ir_method_name(
        self,
        cinfo: Optional[ClassInfo],
        name: str,
        param_types: List[str],
        is_constructor: bool,
    ) -> str:
        if is_constructor:
            if cinfo is None or len(cinfo.constructors) <= 1:
                return "__init__"
            suffix = "_".join(self._mangle_type(t) for t in param_types) or "void"
            return f"__init__{suffix}"

        if cinfo is not None and not cinfo.is_builtin:
            overloads = self._collect_overloads(cinfo, name)
            if len(overloads) > 1:
                suffix = "_".join(self._mangle_type(t) for t in param_types) or "void"
                return f"{name}__{suffix}"
        return name

    def _mangle_type(self, t: str) -> str:
        return t.replace("[]", "_arr").replace("<", "_").replace(">", "").replace(", ", "_").replace(".", "_")

    def _collect_overloads(self, cinfo: ClassInfo, name: str) -> List[Symbol]:
        result: List[Symbol] = []
        visited: Set[str] = set()
        queue: List[ClassInfo] = [cinfo]
        while queue:
            curr = queue.pop(0)
            if curr.name in visited:
                continue
            visited.add(curr.name)
            if name in curr.methods:
                result.extend(curr.methods[name])
            if curr.superclass_name and curr.superclass_name in self.classes:
                sup = self.classes[curr.superclass_name]
                if not sup.is_builtin:
                    queue.append(sup)
        return result

    # =========================================================================
    # Инструкции
    # =========================================================================

    def _push_scope(self) -> None:
        self._local_stack.append({})

    def _pop_scope(self) -> None:
        self._local_stack.pop()

    def _register_local(self, name: str, type_str: str) -> None:
        if self._local_stack:
            self._local_stack[-1][name] = type_str

    def _lookup_local(self, name: str) -> Optional[str]:
        for scope in reversed(self._local_stack):
            if name in scope:
                return scope[name]
        return None

    def _lower_block(self, block: BlockStmt) -> List[IRStmt]:
        self._push_scope()
        stmts: List[IRStmt] = []
        for s in block.statements:
            stmts.extend(self._lower_stmt(s))
        self._pop_scope()
        return stmts

    def _lower_stmt_list(self, stmt: Stmt) -> List[IRStmt]:
        if isinstance(stmt, BlockStmt):
            return self._lower_block(stmt)
        return self._lower_stmt(stmt)

    def _lower_stmt(self, stmt: Stmt) -> List[IRStmt]:
        if isinstance(stmt, EmptyStmt):
            return []

        if isinstance(stmt, BlockStmt):
            return self._lower_block(stmt)

        if isinstance(stmt, VarDeclStmt):
            out: List[IRStmt] = []
            base_t = stmt.var_type.format_type()
            for d in stmt.declarators:
                vtype = base_t + "[]" * d.array_dims
                init_ir: Optional[IRExpr] = None
                if d.initializer is not None:
                    init_ir = self._lower_expr(d.initializer, out, expected_array_type=vtype)
                self._register_local(d.name, vtype)
                out.append(IRVarDecl(name=d.name, var_type=vtype, initializer=init_ir))
            return out

        if isinstance(stmt, ExprStmt):
            return self._lower_expr_stmt(stmt.expression)

        if isinstance(stmt, IfStmt):
            out: List[IRStmt] = []
            cond = self._lower_expr(stmt.condition, out)
            then_body = self._lower_stmt_list(stmt.then_branch)
            else_body = self._lower_stmt_list(stmt.else_branch) if stmt.else_branch else []
            out.append(IRIf(condition=cond, then_body=then_body, else_body=else_body))
            return out

        if isinstance(stmt, WhileStmt):
            out = []
            cond = self._lower_expr(stmt.condition, out)
            body = self._lower_stmt_list(stmt.body)
            out.append(IRWhile(condition=cond, body=body))
            return out

        if isinstance(stmt, DoWhileStmt):
            body = self._lower_stmt_list(stmt.body)
            cond_pre: List[IRStmt] = []
            cond = self._lower_expr(stmt.condition, cond_pre)
            body.extend(cond_pre)
            return [IRDoWhile(body=body, condition=cond)]

        if isinstance(stmt, ForStmt):
            self._push_scope()
            out = []
            if isinstance(stmt.init, VarDeclStmt):
                out.extend(self._lower_stmt(stmt.init))
            elif isinstance(stmt.init, list):
                for e in stmt.init:
                    out.extend(self._lower_expr_stmt(e))

            cond = self._lower_expr(stmt.condition, out) if stmt.condition else IRConst(value=True, ir_type="boolean")
            body = self._lower_stmt_list(stmt.body)
            post_body: List[IRStmt] = []
            for upd in stmt.update:
                post_body.extend(self._lower_expr_stmt(upd))
            out.append(IRWhile(condition=cond, body=body, post_body=post_body))
            self._pop_scope()
            return out

        if isinstance(stmt, ForEachStmt):
            self._push_scope()
            out = []
            vtype = stmt.var_type.format_type()
            iterable = self._lower_expr(stmt.iterable, out)
            self._register_local(stmt.var_name, vtype)
            body = self._lower_stmt_list(stmt.body)
            self._pop_scope()
            out.append(IRForEach(var_name=stmt.var_name, var_type=vtype, iterable=iterable, body=body))
            return out

        if isinstance(stmt, SwitchStmt):
            out = []
            sel = self._lower_expr(stmt.expression, out)
            cases: List[IRSwitchCase] = []
            for c in stmt.cases:
                labels = [None if l is None else self._lower_expr(l, out) for l in c.labels]
                cbody: List[IRStmt] = []
                for s in c.statements:
                    cbody.extend(self._lower_stmt(s))
                cases.append(IRSwitchCase(labels=labels, body=cbody))
            out.append(IRSwitch(expression=sel, cases=cases))
            return out

        if isinstance(stmt, ReturnStmt):
            out = []
            val = self._lower_expr(stmt.value, out) if stmt.value is not None else None
            out.append(IRReturn(value=val))
            return out

        if isinstance(stmt, BreakStmt):
            return [IRBreak(label=stmt.label)]

        if isinstance(stmt, ContinueStmt):
            return [IRContinue(label=stmt.label)]

        if isinstance(stmt, ThrowStmt):
            out = []
            exc = self._lower_expr(stmt.expression, out)
            out.append(IRThrow(exception=exc))
            return out

        if isinstance(stmt, TryStmt):
            self._push_scope()
            try_body: List[IRStmt] = []
            for res in stmt.resources:
                try_body.extend(self._lower_stmt(res))
            try_body.extend(self._lower_block(stmt.try_block))
            self._pop_scope()

            catches: List[IRCatch] = []
            for c in stmt.catches:
                self._push_scope()
                ex_types = [t.format_type() for t in c.exception_types]
                self._register_local(c.var_name, ex_types[0] if ex_types else "Exception")
                cbody = self._lower_block(c.body)
                self._pop_scope()
                catches.append(IRCatch(exception_types=ex_types, var_name=c.var_name, body=cbody))

            finally_body = self._lower_block(stmt.finally_block) if stmt.finally_block else []
            return [IRTry(try_body=try_body, catches=catches, finally_body=finally_body)]

        if isinstance(stmt, AssertStmt):
            out = []
            cond = self._lower_expr(stmt.condition, out)
            msg = self._lower_expr(stmt.message, out) if stmt.message else None
            out.append(IRAssert(condition=cond, message=msg))
            return out

        if isinstance(stmt, SynchronizedStmt):
            out = []
            self._lower_expr(stmt.lock, out)
            out.extend(self._lower_block(stmt.body))
            return out

        return []

    def _lower_expr_stmt(self, expr: Expr) -> List[IRStmt]:
        """Понизить выражение в позиции инструкции без лишних временных переменных."""
        out: List[IRStmt] = []
        if isinstance(expr, UnaryExpr) and expr.operator in ("++", "--"):
            target = self._lower_expr(expr.operand, out)
            op = "+" if expr.operator == "++" else "-"
            one = IRConst(value=1, ir_type=target.ir_type if target.ir_type != "void" else "int")
            rhs = IRBinaryOp(op=op, left=target, right=one, ir_type=target.ir_type)
            out.append(IRAssign(target=target, value=rhs))
            return out

        if isinstance(expr, AssignExpr):
            target = self._lower_expr(expr.target, out)
            rhs = self._lower_expr(expr.value, out)
            if expr.operator != "=":
                base_op = expr.operator[:-1]
                rhs = self._make_binary_op(base_op, target, rhs, self._type_str(expr))
            out.append(IRAssign(target=target, value=rhs))
            return out

        ir_expr = self._lower_expr(expr, out)
        out.append(IRExprStmt(expr=ir_expr))
        return out

    # =========================================================================
    # Выражения
    # =========================================================================

    def _new_temp(self, ir_type: str) -> IRTemp:
        name = f"_t{self._temp_counter}"
        self._temp_counter += 1
        return IRTemp(name=name, ir_type=ir_type)

    def _type_str(self, expr: Optional[Expr]) -> str:
        if expr is not None and isinstance(expr.resolved_type, TypeInfo):
            return str(expr.resolved_type)
        return "Object"

    def _lower_expr(
        self,
        expr: Expr,
        out: List[IRStmt],
        expected_array_type: Optional[str] = None,
    ) -> IRExpr:
        etype = self._type_str(expr)

        if isinstance(expr, LiteralExpr):
            lit_type = "String" if expr.literal_type == "string" else expr.literal_type
            return IRConst(value=expr.value, ir_type=lit_type)

        if isinstance(expr, ThisExpr):
            cname = self._current_class.name if self._current_class else etype
            return IRThis(ir_type=cname)

        if isinstance(expr, SuperExpr):
            sup = (
                self._current_class.superclass_name
                if self._current_class and self._current_class.superclass_name
                else etype
            )
            return IRSuper(ir_type=sup)

        if isinstance(expr, IdentifierExpr):
            return self._lower_identifier(expr, etype)

        if isinstance(expr, BinaryExpr):
            left = self._lower_expr(expr.left, out)
            right = self._lower_expr(expr.right, out)
            return self._make_binary_op(expr.operator, left, right, etype)

        if isinstance(expr, UnaryExpr):
            if expr.operator in ("++", "--"):
                target = self._lower_expr(expr.operand, out)
                op = "+" if expr.operator == "++" else "-"
                one = IRConst(value=1, ir_type=target.ir_type if target.ir_type != "void" else "int")
                updated = IRBinaryOp(op=op, left=target, right=one, ir_type=target.ir_type)
                if expr.is_postfix:
                    tmp = self._new_temp(target.ir_type)
                    out.append(IRVarDecl(name=tmp.name, var_type=tmp.ir_type, initializer=target))
                    out.append(IRAssign(target=target, value=updated))
                    return tmp
                out.append(IRAssign(target=target, value=updated))
                return target

            operand = self._lower_expr(expr.operand, out)
            return IRUnaryOp(op=expr.operator, operand=operand, ir_type=etype)

        if isinstance(expr, AssignExpr):
            target = self._lower_expr(expr.target, out)
            rhs = self._lower_expr(expr.value, out)
            if expr.operator != "=":
                rhs = self._make_binary_op(expr.operator[:-1], target, rhs, etype)
            out.append(IRAssign(target=target, value=rhs))
            return target

        if isinstance(expr, TernaryExpr):
            cond = self._lower_expr(expr.condition, out)
            then_e = self._lower_expr(expr.then_expr, out)
            else_e = self._lower_expr(expr.else_expr, out)
            return IRTernary(condition=cond, then_expr=then_e, else_expr=else_e, ir_type=etype)

        if isinstance(expr, CastExpr):
            inner = self._lower_expr(expr.expression, out)
            tname = expr.target_type.format_type()
            return IRCast(target_type=tname, expr=inner, ir_type=tname)

        if isinstance(expr, InstanceOfExpr):
            inner = self._lower_expr(expr.expression, out)
            return IRInstanceOf(expr=inner, target_type=expr.target_type.format_type(), ir_type="boolean")

        if isinstance(expr, MemberAccessExpr):
            recv = self._lower_expr(expr.obj, out)
            is_static = isinstance(recv, IRVar) and recv.name in self.classes
            return IRFieldAccess(
                receiver=recv,
                field_name=expr.member,
                is_static=is_static,
                ir_type=etype,
            )

        if isinstance(expr, IndexAccessExpr):
            arr = self._lower_expr(expr.array, out)
            idx = self._lower_expr(expr.index, out)
            return IRArrayAccess(array=arr, index=idx, ir_type=etype)

        if isinstance(expr, CallExpr):
            return self._lower_call(expr, out, etype)

        if isinstance(expr, NewObjectExpr):
            args = [self._lower_expr(a, out) for a in expr.arguments]
            return IRNewObject(class_name=expr.type_ref.name, args=args, ir_type=expr.type_ref.format_type())

        if isinstance(expr, NewArrayExpr):
            dims = [self._lower_expr(d, out) if d is not None else None for d in expr.dimensions]
            init_elems = (
                [self._lower_expr(el, out) for el in expr.initializer.elements]
                if expr.initializer is not None
                else None
            )
            arr_type = expr.element_type.format_type() + "[]" * len(expr.dimensions)
            return IRNewArray(
                element_type=expr.element_type.format_type(),
                dimensions=dims,
                initializer=init_elems,
                ir_type=arr_type,
            )

        if isinstance(expr, ArrayInitExpr):
            elems = [self._lower_expr(el, out) for el in expr.elements]
            arr_type = expected_array_type or etype
            return IRArrayLiteral(elements=elems, ir_type=arr_type)

        return IRConst(value=None, ir_type=etype)

    def _lower_identifier(self, expr: IdentifierExpr, etype: str) -> IRExpr:
        local_type = self._lookup_local(expr.name)
        if local_type is not None:
            return IRVar(name=expr.name, ir_type=local_type)

        if expr.name in self.classes:
            return IRVar(name=expr.name, ir_type=expr.name)

        if self._current_class is not None:
            fsym = self._find_field(self._current_class, expr.name)
            if fsym is not None:
                if fsym.is_static:
                    return IRFieldAccess(
                        receiver=IRVar(self._current_class.name, self._current_class.name),
                        field_name=expr.name,
                        is_static=True,
                        ir_type=str(fsym.type_info),
                    )
                return IRFieldAccess(
                    receiver=IRThis(self._current_class.name),
                    field_name=expr.name,
                    is_static=False,
                    ir_type=str(fsym.type_info),
                )

        return IRVar(name=expr.name, ir_type=etype)

    def _lower_call(self, expr: CallExpr, out: List[IRStmt], etype: str) -> IRCall:
        args = [self._lower_expr(a, out) for a in expr.arguments]
        arg_types = [a.ir_type for a in args]

        if isinstance(expr.callee, IdentifierExpr):
            mname = expr.callee.name
            cinfo = self._current_class
            msym = self._find_method_match(cinfo, mname, arg_types) if cinfo else None
            is_static = msym.is_static if msym else False
            callee_kind = "static" if is_static else "instance"
            recv: IRExpr = (
                IRVar(cinfo.name, cinfo.name) if is_static and cinfo
                else IRThis(cinfo.name if cinfo else "Object")
            )
            ir_name = self._resolve_call_ir_name(cinfo, mname, msym)
            return IRCall(
                callee_kind=callee_kind,
                receiver=recv,
                method_name=mname,
                resolved_ir_name=ir_name,
                args=args,
                ir_type=etype,
            )

        if isinstance(expr.callee, MemberAccessExpr):
            recv = self._lower_expr(expr.callee.obj, out)
            mname = expr.callee.member
            recv_cinfo = self.classes.get(recv.ir_type.split("<")[0])
            msym = self._find_method_match(recv_cinfo, mname, arg_types) if recv_cinfo else None

            if isinstance(recv, IRSuper):
                callee_kind = "super"
            elif recv_cinfo is not None and recv_cinfo.is_builtin:
                callee_kind = "builtin"
            elif isinstance(recv, IRVar) and recv.name in self.classes:
                callee_kind = "static"
            else:
                callee_kind = "instance"

            ir_name = self._resolve_call_ir_name(recv_cinfo, mname, msym)
            return IRCall(
                callee_kind=callee_kind,
                receiver=recv,
                method_name=mname,
                resolved_ir_name=ir_name,
                args=args,
                ir_type=etype,
            )

        if isinstance(expr.callee, SuperExpr):
            sup_name = (
                self._current_class.superclass_name
                if self._current_class and self._current_class.superclass_name
                else "Object"
            )
            return IRCall(
                callee_kind="super",
                receiver=IRSuper(ir_type=sup_name),
                method_name="__init__",
                resolved_ir_name="__init__",
                args=args,
                ir_type=etype,
            )

        if isinstance(expr.callee, ThisExpr):
            cname = self._current_class.name if self._current_class else "Object"
            return IRCall(
                callee_kind="instance",
                receiver=IRThis(ir_type=cname),
                method_name="__init__",
                resolved_ir_name="__init__",
                args=args,
                ir_type=etype,
            )

        callee_ir = self._lower_expr(expr.callee, out)
        return IRCall(
            callee_kind="instance",
            receiver=callee_ir,
            method_name="",
            resolved_ir_name="",
            args=args,
            ir_type=etype,
        )

    def _resolve_call_ir_name(
        self, cinfo: Optional[ClassInfo], mname: str, msym: Optional[Symbol]
    ) -> str:
        if cinfo is None or cinfo.is_builtin or msym is None:
            return mname
        overloads = self._collect_overloads(cinfo, mname)
        if len(overloads) > 1:
            suffix = "_".join(self._mangle_type(str(t)) for t in msym.param_types) or "void"
            return f"{mname}__{suffix}"
        return mname

    def _make_binary_op(
        self, op: str, left: IRExpr, right: IRExpr, result_type: str
    ) -> IRBinaryOp:
        is_concat = op == "+" and result_type == "String"
        if is_concat:
            if left.ir_type != "String":
                left = IRCast(target_type="String", expr=left, ir_type="String")
            if right.ir_type != "String":
                right = IRCast(target_type="String", expr=right, ir_type="String")

        is_int_div = op == "/" and result_type in INTEGRAL_TYPES
        return IRBinaryOp(
            op=op,
            left=left,
            right=right,
            ir_type=result_type,
            is_string_concat=is_concat,
            is_int_div=is_int_div,
        )

    def _find_field(self, cinfo: ClassInfo, name: str) -> Optional[Symbol]:
        curr: Optional[ClassInfo] = cinfo
        visited: Set[str] = set()
        while curr is not None and curr.name not in visited:
            visited.add(curr.name)
            if name in curr.fields:
                return curr.fields[name]
            curr = self.classes.get(curr.superclass_name) if curr.superclass_name else None
        return None

    def _find_method_match(
        self, cinfo: Optional[ClassInfo], name: str, arg_types: List[str]
    ) -> Optional[Symbol]:
        if cinfo is None:
            return None
        overloads = self._collect_overloads_including_builtins(cinfo, name)
        if not overloads:
            return None
        for sym in overloads:
            if not sym.is_varargs and len(sym.param_types) == len(arg_types):
                if [str(p) for p in sym.param_types] == arg_types:
                    return sym
        for sym in overloads:
            if not sym.is_varargs and len(sym.param_types) == len(arg_types):
                if all(self._arg_compatible(str(p), a) for p, a in zip(sym.param_types, arg_types)):
                    return sym
        return overloads[0]

    def _arg_compatible(self, param_t: str, arg_t: str) -> bool:
        if param_t == arg_t or param_t == "Object" or arg_t == "null":
            return True
        rank = {"byte": 1, "short": 2, "int": 3, "long": 4, "float": 5, "double": 6}
        if param_t in rank and arg_t in rank:
            return rank[param_t] >= rank[arg_t]
        if arg_t == "char" and param_t in rank:
            return rank[param_t] >= rank["int"]
        return False

    def _collect_overloads_including_builtins(self, cinfo: ClassInfo, name: str) -> List[Symbol]:
        result: List[Symbol] = []
        visited: Set[str] = set()
        queue: List[ClassInfo] = [cinfo]
        while queue:
            curr = queue.pop(0)
            if curr.name in visited:
                continue
            visited.add(curr.name)
            if name in curr.methods:
                result.extend(curr.methods[name])
            if curr.superclass_name and curr.superclass_name in self.classes:
                queue.append(self.classes[curr.superclass_name])
            for iface in curr.interface_names:
                if iface in self.classes:
                    queue.append(self.classes[iface])
        return result
