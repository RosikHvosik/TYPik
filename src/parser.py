"""
Синтаксический анализатор (Parser) для Java — Этап 2 транслятора.

Преобразует поток токенов от Lexer в абстрактное синтаксическое дерево (AST)
методом рекурсивного спуска с разбором выражений по приоритетам операторов
и восстановлением после синтаксических ошибок.
"""

from typing import List, Optional, Tuple
from src.token import Token, TokenType, Position
from src.ast_nodes import (
    ASTNode,
    Annotation,
    ArrayInitExpr,
    AssertStmt,
    AssignExpr,
    BinaryExpr,
    BlockStmt,
    BreakStmt,
    CallExpr,
    CastExpr,
    CatchClause,
    ClassDecl,
    ContinueStmt,
    DoWhileStmt,
    EmptyStmt,
    EnumConstant,
    Expr,
    ExprStmt,
    FieldDecl,
    ForEachStmt,
    ForStmt,
    IdentifierExpr,
    IfStmt,
    ImportDecl,
    IndexAccessExpr,
    InitBlock,
    InstanceOfExpr,
    LiteralExpr,
    MemberAccessExpr,
    MethodDecl,
    NewArrayExpr,
    NewObjectExpr,
    PackageDecl,
    Param,
    Program,
    ReturnStmt,
    Stmt,
    SuperExpr,
    SwitchCase,
    SwitchStmt,
    SynchronizedStmt,
    TernaryExpr,
    ThisExpr,
    ThrowStmt,
    TryStmt,
    TypeRef,
    UnaryExpr,
    VarDeclarator,
    VarDeclStmt,
    WhileStmt,
)


class _ParseFailure(Exception):
    """Внутреннее исключение для синхронизации и отката при разборе."""

    def __init__(self, message: str, position: Position):
        super().__init__(message)
        self.message = message
        self.position = position


class Parser:
    """Синтаксический анализатор Java (рекурсивный спуск)."""

    PRIMITIVE_TYPES = frozenset({
        "boolean", "byte", "short", "int", "long", "char", "float", "double",
    })

    MODIFIERS = frozenset({
        "public", "private", "protected", "static", "final", "abstract",
        "synchronized", "volatile", "transient", "native", "strictfp", "default",
    })

    ASSIGN_OPERATORS = frozenset({
        "=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=", ">>>=",
    })

    DECL_SYNC_KEYWORDS = frozenset({
        "class", "interface", "enum", "public", "private", "protected",
        "static", "final", "abstract", "import", "package",
    })

    STMT_SYNC_KEYWORDS = frozenset({
        "if", "while", "do", "for", "switch", "return", "break", "continue",
        "throw", "try", "assert", "synchronized", "class", "public", "private",
        "protected",
    })

    def __init__(self, tokens: List[Token]):
        self.tokens: List[Token] = tokens or [Token(TokenType.EOF, "", None, Position(1, 1))]
        self.pos: int = 0
        self.errors: List[str] = []
        # Виртуальные '>' при расщеплении '>>' или '>>>' в закрытии generic-аргументов
        self._extra_gt: int = 0

    # =========================================================================
    # Публичный интерфейс
    # =========================================================================

    def parse(self) -> Program:
        """Выполнить синтаксический анализ и вернуть корневой узел Program."""
        start_pos = self._peek().position
        package_decl: Optional[PackageDecl] = None
        imports: List[ImportDecl] = []
        declarations: List[ClassDecl] = []

        if self._check_keyword("package"):
            try:
                package_decl = self._parse_package_decl()
            except _ParseFailure as err:
                self._record_error(err)
                self._synchronize(self.DECL_SYNC_KEYWORDS)

        while self._check_keyword("import"):
            try:
                imports.append(self._parse_import_decl())
            except _ParseFailure as err:
                self._record_error(err)
                self._synchronize(self.DECL_SYNC_KEYWORDS)

        while not self._at_end():
            if self._check_delimiter(";"):
                self._advance()
                continue
            pos_before = self.pos
            try:
                declarations.append(self._parse_type_declaration())
            except _ParseFailure as err:
                self._record_error(err)
                if self.pos == pos_before and not self._at_end():
                    self._advance()
                self._synchronize(self.DECL_SYNC_KEYWORDS, stop_on_rbrace=False)

        return Program(
            package_decl=package_decl,
            imports=imports,
            declarations=declarations,
            position=start_pos,
        )

    def has_errors(self) -> bool:
        """Проверить наличие синтаксических ошибок."""
        return len(self.errors) > 0

    def get_errors(self) -> List[str]:
        """Вернуть копию списка синтаксических ошибок."""
        return self.errors.copy()

    # =========================================================================
    # Управление потоком токенов и откатом
    # =========================================================================

    def _save_state(self) -> Tuple[int, int, int]:
        return (self.pos, self._extra_gt, len(self.errors))

    def _restore_state(self, state: Tuple[int, int, int]) -> None:
        self.pos, self._extra_gt, err_len = state
        del self.errors[err_len:]

    def _peek(self, offset: int = 0) -> Token:
        if self._extra_gt > 0:
            if offset < self._extra_gt:
                prev_pos = self.tokens[max(0, self.pos - 1)].position
                return Token(TokenType.OPERATOR, ">", ">", prev_pos)
            offset -= self._extra_gt

        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _previous(self) -> Token:
        if self.pos > 0:
            return self.tokens[self.pos - 1]
        return self.tokens[0]

    def _at_end(self) -> bool:
        return self._extra_gt == 0 and self._peek().type == TokenType.EOF

    def _advance(self) -> Token:
        if self._extra_gt > 0:
            self._extra_gt -= 1
            prev_pos = self.tokens[max(0, self.pos - 1)].position
            return Token(TokenType.OPERATOR, ">", ">", prev_pos)

        tok = self._peek()
        if tok.type != TokenType.EOF:
            self.pos += 1
        return tok

    def _check(self, token_type: TokenType, lexeme: Optional[str] = None) -> bool:
        tok = self._peek()
        if tok.type != token_type:
            return False
        if lexeme is not None and tok.lexeme != lexeme:
            return False
        return True

    def _check_keyword(self, *keywords: str) -> bool:
        tok = self._peek()
        return tok.type == TokenType.KEYWORD and tok.lexeme in keywords

    def _check_delimiter(self, *delims: str) -> bool:
        tok = self._peek()
        return tok.type == TokenType.DELIMITER and tok.lexeme in delims

    def _check_operator(self, *ops: str) -> bool:
        tok = self._peek()
        return tok.type == TokenType.OPERATOR and tok.lexeme in ops

    def _match_keyword(self, *keywords: str) -> Optional[Token]:
        if self._check_keyword(*keywords):
            return self._advance()
        return None

    def _match_delimiter(self, *delims: str) -> Optional[Token]:
        if self._check_delimiter(*delims):
            return self._advance()
        return None

    def _match_operator(self, *ops: str) -> Optional[Token]:
        if self._check_operator(*ops):
            return self._advance()
        return None

    def _expect(self, token_type: TokenType, lexeme: Optional[str] = None,
                message: Optional[str] = None) -> Token:
        tok = self._peek()
        if tok.type == token_type and (lexeme is None or tok.lexeme == lexeme):
            return self._advance()
        expected = f"'{lexeme}'" if lexeme else token_type.name
        msg = message or f"Expected {expected}, got '{tok.lexeme or 'EOF'}'"
        raise _ParseFailure(msg, tok.position)

    def _expect_identifier(self, message: str = "Expected identifier") -> Token:
        return self._expect(TokenType.IDENTIFIER, message=message)

    def _expect_semicolon(self) -> Token:
        return self._expect(TokenType.DELIMITER, ";", "Expected ';'")

    def _consume_generic_gt(self) -> None:
        """Потребить '>' при закрытии списка generic-параметров, расщепляя >>/>>>."""
        tok = self._peek()
        if tok.type == TokenType.OPERATOR:
            if tok.lexeme == ">":
                self._advance()
                return
            if tok.lexeme == ">>":
                self._advance()
                self._extra_gt += 1
                return
            if tok.lexeme == ">>>":
                self._advance()
                self._extra_gt += 2
                return
        raise _ParseFailure(
            f"Expected '>', got '{tok.lexeme or 'EOF'}'", tok.position
        )

    def _record_error(self, err: _ParseFailure) -> None:
        self.errors.append(f"Syntax error at {err.position}: {err.message}")

    def _synchronize(self, sync_keywords: frozenset, stop_on_rbrace: bool = True) -> None:
        """Восстановление после синтаксической ошибки до безопасной границы."""
        self._extra_gt = 0
        while not self._at_end():
            if self._check_delimiter(";"):
                self._advance()
                continue
            if stop_on_rbrace and self._check_delimiter("}"):
                return
            if self._peek().type == TokenType.KEYWORD and self._peek().lexeme in sync_keywords:
                return
            self._advance()

    # =========================================================================
    # Package, Import, Аннотации, Модификаторы, Типы
    # =========================================================================

    def _parse_qualified_name(self) -> str:
        parts = [self._expect_identifier("Expected name").lexeme]
        while self._match_operator("."):
            parts.append(self._expect_identifier("Expected identifier after '.'").lexeme)
        return ".".join(parts)

    def _parse_package_decl(self) -> PackageDecl:
        kw = self._expect(TokenType.KEYWORD, "package")
        name = self._parse_qualified_name()
        self._expect_semicolon()
        return PackageDecl(name=name, position=kw.position)

    def _parse_import_decl(self) -> ImportDecl:
        kw = self._expect(TokenType.KEYWORD, "import")
        is_static = self._match_keyword("static") is not None
        parts = [self._expect_identifier("Expected import path").lexeme]
        is_wildcard = False
        while self._match_operator("."):
            if self._match_operator("*"):
                is_wildcard = True
                break
            parts.append(self._expect_identifier("Expected identifier in import path").lexeme)
        self._expect_semicolon()
        return ImportDecl(
            path=".".join(parts),
            is_wildcard=is_wildcard,
            is_static=is_static,
            position=kw.position,
        )

    def _parse_annotations_and_modifiers(self) -> Tuple[List[Annotation], List[str]]:
        annotations: List[Annotation] = []
        modifiers: List[str] = []
        while True:
            if self._check_delimiter("@"):
                annotations.append(self._parse_annotation())
            elif self._peek().type == TokenType.KEYWORD and self._peek().lexeme in self.MODIFIERS:
                modifiers.append(self._advance().lexeme)
            else:
                break
        return annotations, modifiers

    def _parse_annotation(self) -> Annotation:
        at_tok = self._expect(TokenType.DELIMITER, "@")
        name = self._parse_qualified_name()
        args: List[Expr] = []
        if self._match_delimiter("("):
            if not self._check_delimiter(")"):
                args.append(self._parse_expression())
                while self._match_delimiter(","):
                    args.append(self._parse_expression())
            self._expect(TokenType.DELIMITER, ")", "Expected ')' after annotation arguments")
        return Annotation(name=name, arguments=args, position=at_tok.position)

    def _parse_type_params(self) -> List[str]:
        type_params: List[str] = []
        if not self._match_operator("<"):
            return type_params
        while not self._at_end():
            name = self._expect_identifier("Expected type parameter name").lexeme
            type_params.append(name)
            if self._match_keyword("extends"):
                self._parse_type_ref()
                while self._match_operator("&"):
                    self._parse_type_ref()
            if self._match_delimiter(","):
                continue
            break
        self._consume_generic_gt()
        return type_params

    def _parse_type_ref(self, allow_void: bool = False) -> TypeRef:
        tok = self._peek()
        if allow_void and tok.type == TokenType.KEYWORD and tok.lexeme == "void":
            self._advance()
            return TypeRef(name="void", position=tok.position)

        if tok.type == TokenType.KEYWORD and tok.lexeme in self.PRIMITIVE_TYPES:
            self._advance()
            dims = self._parse_array_brackets()
            return TypeRef(name=tok.lexeme, array_dims=dims, position=tok.position)

        if tok.type != TokenType.IDENTIFIER:
            raise _ParseFailure(
                f"Expected type name, got '{tok.lexeme or 'EOF'}'", tok.position
            )

        name = self._parse_qualified_name()
        type_args: List[TypeRef] = []
        if self._match_operator("<"):
            if not self._check_operator(">", ">>", ">>>"):
                type_args.append(self._parse_type_argument())
                while self._match_delimiter(","):
                    type_args.append(self._parse_type_argument())
            self._consume_generic_gt()

        dims = self._parse_array_brackets()
        return TypeRef(name=name, type_args=type_args, array_dims=dims, position=tok.position)

    def _parse_type_argument(self) -> TypeRef:
        tok = self._peek()
        if self._match_operator("?"):
            bound: Optional[str] = None
            bound_types: List[TypeRef] = []
            if self._match_keyword("extends"):
                bound = "extends"
                bound_types.append(self._parse_type_ref())
            elif self._match_keyword("super"):
                bound = "super"
                bound_types.append(self._parse_type_ref())
            return TypeRef(
                name="?",
                type_args=bound_types,
                is_wildcard=True,
                wildcard_bound=bound,
                position=tok.position,
            )
        return self._parse_type_ref()

    def _parse_array_brackets(self) -> int:
        dims = 0
        while self._check_delimiter("[") and self._peek(1).type == TokenType.DELIMITER and self._peek(1).lexeme == "]":
            self._advance()
            self._advance()
            dims += 1
        return dims

    # =========================================================================
    # Классы, Интерфейсы, Enum, Члены классов
    # =========================================================================

    def _parse_type_declaration(
        self,
        annotations: Optional[List[Annotation]] = None,
        modifiers: Optional[List[str]] = None,
    ) -> ClassDecl:
        if annotations is None or modifiers is None:
            annotations, modifiers = self._parse_annotations_and_modifiers()

        kw = self._peek()
        if not self._check_keyword("class", "interface", "enum"):
            raise _ParseFailure(
                f"Expected 'class', 'interface' or 'enum', got '{kw.lexeme or 'EOF'}'",
                kw.position,
            )
        kind = self._advance().lexeme
        name = self._expect_identifier(f"Expected {kind} name").lexeme
        type_params = self._parse_type_params()

        superclass: Optional[TypeRef] = None
        interfaces: List[TypeRef] = []

        if kind == "class":
            if self._match_keyword("extends"):
                superclass = self._parse_type_ref()
            if self._match_keyword("implements"):
                interfaces.append(self._parse_type_ref())
                while self._match_delimiter(","):
                    interfaces.append(self._parse_type_ref())
        elif kind == "interface":
            if self._match_keyword("extends"):
                interfaces.append(self._parse_type_ref())
                while self._match_delimiter(","):
                    interfaces.append(self._parse_type_ref())
        elif kind == "enum":
            if self._match_keyword("implements"):
                interfaces.append(self._parse_type_ref())
                while self._match_delimiter(","):
                    interfaces.append(self._parse_type_ref())

        self._expect(TokenType.DELIMITER, "{", f"Expected '{{' in {kind} '{name}'")

        enum_constants: List[EnumConstant] = []
        members: List[ASTNode] = []

        if kind == "enum":
            enum_constants = self._parse_enum_constants()

        while not self._at_end() and not self._check_delimiter("}"):
            if self._check_delimiter(";"):
                self._advance()
                continue
            pos_before = self.pos
            try:
                members.append(self._parse_class_member())
            except _ParseFailure as err:
                self._record_error(err)
                if self.pos == pos_before and not self._at_end():
                    self._advance()
                self._synchronize(self.DECL_SYNC_KEYWORDS)

        self._expect(TokenType.DELIMITER, "}", f"Expected '}}' at end of {kind} '{name}'")
        return ClassDecl(
            name=name,
            kind=kind,
            modifiers=modifiers,
            annotations=annotations,
            type_params=type_params,
            superclass=superclass,
            interfaces=interfaces,
            enum_constants=enum_constants,
            members=members,
            position=kw.position,
        )

    def _parse_enum_constants(self) -> List[EnumConstant]:
        constants: List[EnumConstant] = []
        if self._check_delimiter("}") or self._check_delimiter(";"):
            self._match_delimiter(";")
            return constants

        while self._check(TokenType.IDENTIFIER):
            tok = self._advance()
            args: List[Expr] = []
            if self._match_delimiter("("):
                args = self._parse_argument_list()
                self._expect(TokenType.DELIMITER, ")", "Expected ')' after enum arguments")
            constants.append(EnumConstant(name=tok.lexeme, arguments=args, position=tok.position))
            if not self._match_delimiter(","):
                break
            if self._check_delimiter(";") or self._check_delimiter("}"):
                break

        self._match_delimiter(";")
        return constants

    def _parse_class_member(self) -> ASTNode:
        annotations, modifiers = self._parse_annotations_and_modifiers()

        # Блок инициализации: static { ... } или { ... }
        if self._check_delimiter("{"):
            is_static = "static" in modifiers
            block = self._parse_block()
            return InitBlock(body=block, is_static=is_static, position=block.position)

        # Вложенный class / interface / enum
        if self._check_keyword("class", "interface", "enum"):
            return self._parse_type_declaration(annotations=annotations, modifiers=modifiers)

        type_params = self._parse_type_params()

        # Конструктор: Identifier ( ... )
        if (
            self._check(TokenType.IDENTIFIER)
            and self._peek(1).type == TokenType.DELIMITER
            and self._peek(1).lexeme == "("
        ):
            name_tok = self._advance()
            params = self._parse_param_list()
            throws_types = self._parse_throws_clause()
            body = self._parse_block()
            return MethodDecl(
                name=name_tok.lexeme,
                return_type=None,
                params=params,
                body=body,
                modifiers=modifiers,
                annotations=annotations,
                throws_types=throws_types,
                type_params=type_params,
                is_constructor=True,
                position=name_tok.position,
            )

        member_type = self._parse_type_ref(allow_void=True)
        name_tok = self._expect_identifier("Expected member name")

        # Метод: Type name ( ... )
        if self._check_delimiter("("):
            params = self._parse_param_list()
            extra_dims = self._parse_array_brackets()
            if extra_dims:
                member_type.array_dims += extra_dims
            throws_types = self._parse_throws_clause()
            body = None if self._match_delimiter(";") else self._parse_block()
            return MethodDecl(
                name=name_tok.lexeme,
                return_type=member_type,
                params=params,
                body=body,
                modifiers=modifiers,
                annotations=annotations,
                throws_types=throws_types,
                type_params=type_params,
                is_constructor=False,
                position=name_tok.position,
            )

        # Поле класса: Type declarator (, declarator)* ;
        declarators = [self._parse_var_declarator_tail(name_tok)]
        while self._match_delimiter(","):
            decl_name = self._expect_identifier("Expected field name")
            declarators.append(self._parse_var_declarator_tail(decl_name))
        self._expect_semicolon()

        return FieldDecl(
            var_type=member_type,
            declarators=declarators,
            modifiers=modifiers,
            annotations=annotations,
            position=member_type.position,
        )

    def _parse_param_list(self) -> List[Param]:
        self._expect(TokenType.DELIMITER, "(", "Expected '('")
        params: List[Param] = []
        if not self._check_delimiter(")"):
            params.append(self._parse_param())
            while self._match_delimiter(","):
                params.append(self._parse_param())
        self._expect(TokenType.DELIMITER, ")", "Expected ')'")
        return params

    def _parse_param(self) -> Param:
        _, modifiers = self._parse_annotations_and_modifiers()
        is_final = "final" in modifiers
        param_type = self._parse_type_ref()
        is_varargs = False
        if (
            self._check_operator(".")
            and self._peek(1).type == TokenType.OPERATOR and self._peek(1).lexeme == "."
            and self._peek(2).type == TokenType.OPERATOR and self._peek(2).lexeme == "."
        ):
            self._advance()
            self._advance()
            self._advance()
            is_varargs = True
        name_tok = self._expect_identifier("Expected parameter name")
        extra_dims = self._parse_array_brackets()
        return Param(
            param_type=param_type,
            name=name_tok.lexeme,
            array_dims=extra_dims,
            is_varargs=is_varargs,
            is_final=is_final,
            position=name_tok.position,
        )

    def _parse_throws_clause(self) -> List[TypeRef]:
        throws_types: List[TypeRef] = []
        if self._match_keyword("throws"):
            throws_types.append(self._parse_type_ref())
            while self._match_delimiter(","):
                throws_types.append(self._parse_type_ref())
        return throws_types

    def _parse_var_declarator_tail(self, name_tok: Token) -> VarDeclarator:
        dims = self._parse_array_brackets()
        initializer: Optional[Expr] = None
        if self._match_operator("="):
            initializer = self._parse_var_initializer()
        return VarDeclarator(
            name=name_tok.lexeme,
            array_dims=dims,
            initializer=initializer,
            position=name_tok.position,
        )

    def _parse_var_initializer(self) -> Expr:
        if self._check_delimiter("{"):
            return self._parse_array_initializer()
        return self._parse_expression()

    def _parse_array_initializer(self) -> ArrayInitExpr:
        lbrace = self._expect(TokenType.DELIMITER, "{")
        elements: List[Expr] = []
        while not self._at_end() and not self._check_delimiter("}"):
            elements.append(self._parse_var_initializer())
            if not self._match_delimiter(","):
                break
            if self._check_delimiter("}"):
                break
        self._expect(TokenType.DELIMITER, "}", "Expected '}' in array initializer")
        return ArrayInitExpr(elements=elements, position=lbrace.position)

    # =========================================================================
    # Инструкции (Statements)
    # =========================================================================

    def _parse_block(self) -> BlockStmt:
        lbrace = self._expect(TokenType.DELIMITER, "{", "Expected '{'")
        statements: List[Stmt] = []
        while not self._at_end() and not self._check_delimiter("}"):
            pos_before = self.pos
            try:
                statements.append(self._parse_statement())
            except _ParseFailure as err:
                self._record_error(err)
                if self.pos == pos_before and not self._at_end():
                    self._advance()
                self._synchronize(self.STMT_SYNC_KEYWORDS)
        self._expect(TokenType.DELIMITER, "}", "Expected '}'")
        return BlockStmt(statements=statements, position=lbrace.position)

    def _parse_statement(self) -> Stmt:
        tok = self._peek()

        if self._match_delimiter(";"):
            return EmptyStmt(position=tok.position)
        if self._check_delimiter("{"):
            return self._parse_block()
        if self._check_keyword("if"):
            return self._parse_if_stmt()
        if self._check_keyword("while"):
            return self._parse_while_stmt()
        if self._check_keyword("do"):
            return self._parse_do_while_stmt()
        if self._check_keyword("for"):
            return self._parse_for_stmt()
        if self._check_keyword("switch"):
            return self._parse_switch_stmt()
        if self._check_keyword("return"):
            return self._parse_return_stmt()
        if self._check_keyword("break"):
            return self._parse_break_stmt()
        if self._check_keyword("continue"):
            return self._parse_continue_stmt()
        if self._check_keyword("throw"):
            return self._parse_throw_stmt()
        if self._check_keyword("try"):
            return self._parse_try_stmt()
        if self._check_keyword("assert"):
            return self._parse_assert_stmt()
        if self._check_keyword("synchronized"):
            return self._parse_synchronized_stmt()

        # Локальное объявление переменной: гарантированно с final или примитивным типом
        if self._check_keyword("final") or (
            tok.type == TokenType.KEYWORD and tok.lexeme in self.PRIMITIVE_TYPES
        ):
            decl = self._parse_local_var_decl()
            self._expect_semicolon()
            return decl

        # Возможное объявление переменной ссылочного типа (String x = ...; / List<T> l;)
        if tok.type == TokenType.IDENTIFIER:
            saved = self._save_state()
            try:
                decl = self._parse_local_var_decl()
                self._expect_semicolon()
                return decl
            except _ParseFailure:
                self._restore_state(saved)

        expr = self._parse_expression()
        self._expect_semicolon()
        return ExprStmt(expression=expr, position=expr.position)

    def _parse_local_var_decl(self) -> VarDeclStmt:
        start_pos = self._peek().position
        is_final = self._match_keyword("final") is not None
        var_type = self._parse_type_ref()
        first_name = self._expect_identifier("Expected variable name")
        declarators = [self._parse_var_declarator_tail(first_name)]
        while self._match_delimiter(","):
            next_name = self._expect_identifier("Expected variable name")
            declarators.append(self._parse_var_declarator_tail(next_name))
        return VarDeclStmt(
            var_type=var_type,
            declarators=declarators,
            is_final=is_final,
            position=start_pos,
        )

    def _parse_if_stmt(self) -> IfStmt:
        kw = self._expect(TokenType.KEYWORD, "if")
        self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'if'")
        condition = self._parse_expression()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after if condition")
        then_branch = self._parse_statement()
        else_branch = self._parse_statement() if self._match_keyword("else") else None
        return IfStmt(
            condition=condition,
            then_branch=then_branch,
            else_branch=else_branch,
            position=kw.position,
        )

    def _parse_while_stmt(self) -> WhileStmt:
        kw = self._expect(TokenType.KEYWORD, "while")
        self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'while'")
        condition = self._parse_expression()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after while condition")
        body = self._parse_statement()
        return WhileStmt(condition=condition, body=body, position=kw.position)

    def _parse_do_while_stmt(self) -> DoWhileStmt:
        kw = self._expect(TokenType.KEYWORD, "do")
        body = self._parse_statement()
        self._expect(TokenType.KEYWORD, "while", "Expected 'while' after do body")
        self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'while'")
        condition = self._parse_expression()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after do-while condition")
        self._expect_semicolon()
        return DoWhileStmt(body=body, condition=condition, position=kw.position)

    def _parse_for_stmt(self) -> Stmt:
        kw = self._expect(TokenType.KEYWORD, "for")
        self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'for'")

        # Проверка на enhanced for-each: for (Type name : iterable)
        saved = self._save_state()
        try:
            is_final = self._match_keyword("final") is not None
            var_type = self._parse_type_ref()
            var_name = self._expect_identifier("Expected loop variable")
            self._expect(TokenType.OPERATOR, ":", "Expected ':'")
            iterable = self._parse_expression()
            self._expect(TokenType.DELIMITER, ")", "Expected ')' in for-each")
            body = self._parse_statement()
            return ForEachStmt(
                var_type=var_type,
                var_name=var_name.lexeme,
                iterable=iterable,
                body=body,
                is_final=is_final,
                position=kw.position,
            )
        except _ParseFailure:
            self._restore_state(saved)

        # Классический for (init; condition; update)
        init = None
        if not self._check_delimiter(";"):
            if self._check_keyword("final") or (
                self._peek().type == TokenType.KEYWORD and self._peek().lexeme in self.PRIMITIVE_TYPES
            ):
                init = self._parse_local_var_decl()
            else:
                saved_init = self._save_state()
                try:
                    init = self._parse_local_var_decl()
                except _ParseFailure:
                    self._restore_state(saved_init)
                    init = self._parse_expr_list()
        self._expect_semicolon()

        condition = None if self._check_delimiter(";") else self._parse_expression()
        self._expect_semicolon()

        update = [] if self._check_delimiter(")") else self._parse_expr_list()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after for clauses")
        body = self._parse_statement()
        return ForStmt(
            init=init,
            condition=condition,
            update=update,
            body=body,
            position=kw.position,
        )

    def _parse_expr_list(self) -> List[Expr]:
        exprs = [self._parse_expression()]
        while self._match_delimiter(","):
            exprs.append(self._parse_expression())
        return exprs

    def _parse_switch_stmt(self) -> SwitchStmt:
        kw = self._expect(TokenType.KEYWORD, "switch")
        self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'switch'")
        expr = self._parse_expression()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after switch expression")
        self._expect(TokenType.DELIMITER, "{", "Expected '{' in switch")

        cases: List[SwitchCase] = []
        while not self._at_end() and not self._check_delimiter("}"):
            if not self._check_keyword("case", "default"):
                raise _ParseFailure(
                    f"Expected 'case' or 'default' in switch, got '{self._peek().lexeme}'",
                    self._peek().position,
                )
            case_pos = self._peek().position
            labels: List[Optional[Expr]] = []
            while self._check_keyword("case", "default"):
                if self._match_keyword("case"):
                    labels.append(self._parse_expression())
                else:
                    self._advance()  # default
                    labels.append(None)
                self._expect(TokenType.OPERATOR, ":", "Expected ':' after case label")

            stmts: List[Stmt] = []
            while (
                not self._at_end()
                and not self._check_delimiter("}")
                and not self._check_keyword("case", "default")
            ):
                stmts.append(self._parse_statement())

            cases.append(SwitchCase(labels=labels, statements=stmts, position=case_pos))

        self._expect(TokenType.DELIMITER, "}", "Expected '}' at end of switch")
        return SwitchStmt(expression=expr, cases=cases, position=kw.position)

    def _parse_return_stmt(self) -> ReturnStmt:
        kw = self._expect(TokenType.KEYWORD, "return")
        value = None if self._check_delimiter(";") else self._parse_expression()
        self._expect_semicolon()
        return ReturnStmt(value=value, position=kw.position)

    def _parse_break_stmt(self) -> BreakStmt:
        kw = self._expect(TokenType.KEYWORD, "break")
        label = self._advance().lexeme if self._check(TokenType.IDENTIFIER) else None
        self._expect_semicolon()
        return BreakStmt(label=label, position=kw.position)

    def _parse_continue_stmt(self) -> ContinueStmt:
        kw = self._expect(TokenType.KEYWORD, "continue")
        label = self._advance().lexeme if self._check(TokenType.IDENTIFIER) else None
        self._expect_semicolon()
        return ContinueStmt(label=label, position=kw.position)

    def _parse_throw_stmt(self) -> ThrowStmt:
        kw = self._expect(TokenType.KEYWORD, "throw")
        expr = self._parse_expression()
        self._expect_semicolon()
        return ThrowStmt(expression=expr, position=kw.position)

    def _parse_try_stmt(self) -> TryStmt:
        kw = self._expect(TokenType.KEYWORD, "try")
        resources: List[VarDeclStmt] = []
        if self._match_delimiter("("):
            while not self._at_end() and not self._check_delimiter(")"):
                resources.append(self._parse_local_var_decl())
                if not self._match_delimiter(";"):
                    break
            self._expect(TokenType.DELIMITER, ")", "Expected ')' after try resources")

        try_block = self._parse_block()
        catches: List[CatchClause] = []
        while self._check_keyword("catch"):
            catch_kw = self._advance()
            self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'catch'")
            self._match_keyword("final")
            ex_types = [self._parse_type_ref()]
            while self._match_operator("|"):
                ex_types.append(self._parse_type_ref())
            var_name = self._expect_identifier("Expected exception variable name").lexeme
            self._expect(TokenType.DELIMITER, ")", "Expected ')' after catch parameter")
            catch_body = self._parse_block()
            catches.append(CatchClause(
                exception_types=ex_types,
                var_name=var_name,
                body=catch_body,
                position=catch_kw.position,
            ))

        finally_block = self._parse_block() if self._match_keyword("finally") else None
        return TryStmt(
            try_block=try_block,
            catches=catches,
            finally_block=finally_block,
            resources=resources,
            position=kw.position,
        )

    def _parse_assert_stmt(self) -> AssertStmt:
        kw = self._expect(TokenType.KEYWORD, "assert")
        condition = self._parse_expression()
        message = self._parse_expression() if self._match_operator(":") else None
        self._expect_semicolon()
        return AssertStmt(condition=condition, message=message, position=kw.position)

    def _parse_synchronized_stmt(self) -> SynchronizedStmt:
        kw = self._expect(TokenType.KEYWORD, "synchronized")
        self._expect(TokenType.DELIMITER, "(", "Expected '(' after 'synchronized'")
        lock = self._parse_expression()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after lock expression")
        body = self._parse_block()
        return SynchronizedStmt(lock=lock, body=body, position=kw.position)

    # =========================================================================
    # Выражения (Expressions) по приоритетам операторов Java
    # =========================================================================

    def _parse_expression(self) -> Expr:
        return self._parse_assignment()

    def _parse_assignment(self) -> Expr:
        expr = self._parse_ternary()
        if self._peek().type == TokenType.OPERATOR and self._peek().lexeme in self.ASSIGN_OPERATORS:
            op = self._advance()
            value = self._parse_assignment()
            return AssignExpr(target=expr, operator=op.lexeme, value=value, position=expr.position)
        return expr

    def _parse_ternary(self) -> Expr:
        cond = self._parse_logical_or()
        if self._match_operator("?"):
            then_expr = self._parse_expression()
            self._expect(TokenType.OPERATOR, ":", "Expected ':' in ternary expression")
            else_expr = self._parse_ternary()
            return TernaryExpr(
                condition=cond,
                then_expr=then_expr,
                else_expr=else_expr,
                position=cond.position,
            )
        return cond

    def _parse_binary_left(self, next_fn, operators: Tuple[str, ...]) -> Expr:
        expr = next_fn()
        while self._check_operator(*operators):
            op = self._advance()
            right = next_fn()
            expr = BinaryExpr(left=expr, operator=op.lexeme, right=right, position=expr.position)
        return expr

    def _parse_logical_or(self) -> Expr:
        return self._parse_binary_left(self._parse_logical_and, ("||",))

    def _parse_logical_and(self) -> Expr:
        return self._parse_binary_left(self._parse_bitwise_or, ("&&",))

    def _parse_bitwise_or(self) -> Expr:
        return self._parse_binary_left(self._parse_bitwise_xor, ("|",))

    def _parse_bitwise_xor(self) -> Expr:
        return self._parse_binary_left(self._parse_bitwise_and, ("^",))

    def _parse_bitwise_and(self) -> Expr:
        return self._parse_binary_left(self._parse_equality, ("&",))

    def _parse_equality(self) -> Expr:
        return self._parse_binary_left(self._parse_relational, ("==", "!="))

    def _parse_relational(self) -> Expr:
        expr = self._parse_shift()
        while True:
            if self._check_operator("<", ">", "<=", ">="):
                op = self._advance()
                right = self._parse_shift()
                expr = BinaryExpr(left=expr, operator=op.lexeme, right=right, position=expr.position)
            elif self._match_keyword("instanceof"):
                target_type = self._parse_type_ref()
                expr = InstanceOfExpr(expression=expr, target_type=target_type, position=expr.position)
            else:
                break
        return expr

    def _parse_shift(self) -> Expr:
        return self._parse_binary_left(self._parse_additive, ("<<", ">>", ">>>"))

    def _parse_additive(self) -> Expr:
        return self._parse_binary_left(self._parse_multiplicative, ("+", "-"))

    def _parse_multiplicative(self) -> Expr:
        return self._parse_binary_left(self._parse_unary, ("*", "/", "%"))

    def _parse_unary(self) -> Expr:
        if self._check_operator("++", "--", "+", "-", "~", "!"):
            op = self._advance()
            operand = self._parse_unary()
            return UnaryExpr(
                operator=op.lexeme,
                operand=operand,
                is_postfix=False,
                position=op.position,
            )

        # Проверка приведения типа: (Type) expr
        if self._check_delimiter("("):
            cast_expr = self._try_parse_cast()
            if cast_expr is not None:
                return cast_expr

        return self._parse_postfix()

    def _try_parse_cast(self) -> Optional[CastExpr]:
        saved = self._save_state()
        try:
            lparen = self._expect(TokenType.DELIMITER, "(")
            target_type = self._parse_type_ref()
            self._expect(TokenType.DELIMITER, ")")
            next_tok = self._peek()

            is_primitive = (
                target_type.name in self.PRIMITIVE_TYPES and target_type.array_dims == 0
            )
            # Для ссылочного типа (Foo) x не трактуем (Foo) + y или (Foo) - y как cast
            valid_after_cast = (
                next_tok.type in (
                    TokenType.IDENTIFIER,
                    TokenType.INTEGER_LITERAL,
                    TokenType.FLOATING_POINT_LITERAL,
                    TokenType.STRING_LITERAL,
                    TokenType.CHAR_LITERAL,
                    TokenType.BOOLEAN_LITERAL,
                    TokenType.NULL_LITERAL,
                )
                or (next_tok.type == TokenType.DELIMITER and next_tok.lexeme == "(")
                or (next_tok.type == TokenType.KEYWORD and next_tok.lexeme in ("new", "this", "super"))
                or (next_tok.type == TokenType.OPERATOR and next_tok.lexeme in ("!", "~", "++", "--"))
                or (is_primitive and next_tok.type == TokenType.OPERATOR and next_tok.lexeme in ("+", "-"))
            )
            if not valid_after_cast:
                self._restore_state(saved)
                return None

            operand = self._parse_unary()
            return CastExpr(target_type=target_type, expression=operand, position=lparen.position)
        except _ParseFailure:
            self._restore_state(saved)
            return None

    def _parse_postfix(self) -> Expr:
        expr = self._parse_primary()
        while True:
            if self._match_operator("."):
                if self._match_keyword("this"):
                    expr = MemberAccessExpr(obj=expr, member="this", position=expr.position)
                elif self._match_keyword("class"):
                    expr = MemberAccessExpr(obj=expr, member="class", position=expr.position)
                else:
                    member = self._expect_identifier("Expected member name after '.'").lexeme
                    expr = MemberAccessExpr(obj=expr, member=member, position=expr.position)
            elif self._match_delimiter("("):
                args = self._parse_argument_list()
                self._expect(TokenType.DELIMITER, ")", "Expected ')' after arguments")
                expr = CallExpr(callee=expr, arguments=args, position=expr.position)
            elif self._match_delimiter("["):
                index = self._parse_expression()
                self._expect(TokenType.DELIMITER, "]", "Expected ']' after array index")
                expr = IndexAccessExpr(array=expr, index=index, position=expr.position)
            elif self._check_operator("++", "--"):
                op = self._advance()
                expr = UnaryExpr(
                    operator=op.lexeme,
                    operand=expr,
                    is_postfix=True,
                    position=expr.position,
                )
            else:
                break
        return expr

    def _parse_argument_list(self) -> List[Expr]:
        args: List[Expr] = []
        if not self._check_delimiter(")"):
            args.append(self._parse_expression())
            while self._match_delimiter(","):
                args.append(self._parse_expression())
        return args

    def _parse_primary(self) -> Expr:
        tok = self._peek()

        if tok.type == TokenType.INTEGER_LITERAL:
            self._advance()
            lit_type = "long" if tok.lexeme.endswith(("L", "l")) else "int"
            return LiteralExpr(value=tok.value, literal_type=lit_type, lexeme=tok.lexeme, position=tok.position)

        if tok.type == TokenType.FLOATING_POINT_LITERAL:
            self._advance()
            lit_type = "float" if tok.lexeme.endswith(("f", "F")) else "double"
            return LiteralExpr(value=tok.value, literal_type=lit_type, lexeme=tok.lexeme, position=tok.position)

        if tok.type == TokenType.STRING_LITERAL:
            self._advance()
            return LiteralExpr(value=tok.value, literal_type="string", lexeme=tok.lexeme, position=tok.position)

        if tok.type == TokenType.CHAR_LITERAL:
            self._advance()
            return LiteralExpr(value=tok.value, literal_type="char", lexeme=tok.lexeme, position=tok.position)

        if tok.type == TokenType.BOOLEAN_LITERAL:
            self._advance()
            return LiteralExpr(value=tok.value, literal_type="boolean", lexeme=tok.lexeme, position=tok.position)

        if tok.type == TokenType.NULL_LITERAL:
            self._advance()
            return LiteralExpr(value=None, literal_type="null", lexeme=tok.lexeme, position=tok.position)

        if self._match_keyword("this"):
            return ThisExpr(position=tok.position)

        if self._match_keyword("super"):
            return SuperExpr(position=tok.position)

        if self._match_keyword("new"):
            return self._parse_new_expr(tok.position)

        if tok.type == TokenType.IDENTIFIER:
            self._advance()
            # Обработка ClassName.class для примитивов не нужна тут, а Foo.class ловится в postfix
            return IdentifierExpr(name=tok.lexeme, position=tok.position)

        # Примитивный литерал класса: int.class
        if tok.type == TokenType.KEYWORD and tok.lexeme in self.PRIMITIVE_TYPES:
            if self._peek(1).type == TokenType.OPERATOR and self._peek(1).lexeme == ".":
                self._advance()
                return IdentifierExpr(name=tok.lexeme, position=tok.position)

        if self._match_delimiter("("):
            expr = self._parse_expression()
            self._expect(TokenType.DELIMITER, ")", "Expected ')' after expression")
            return expr

        raise _ParseFailure(
            f"Unexpected token '{tok.lexeme or 'EOF'}' ({tok.type.name})", tok.position
        )

    def _parse_new_expr(self, start_pos: Position) -> Expr:
        # Базовое имя типа (без [] на конце, чтобы не съесть размеры массива)
        tok = self._peek()
        if tok.type == TokenType.KEYWORD and tok.lexeme in self.PRIMITIVE_TYPES:
            base_name = self._advance().lexeme
            base_type = TypeRef(name=base_name, position=tok.position)
        else:
            name = self._parse_qualified_name()
            type_args: List[TypeRef] = []
            if self._match_operator("<"):
                if not self._check_operator(">", ">>", ">>>"):
                    type_args.append(self._parse_type_argument())
                    while self._match_delimiter(","):
                        type_args.append(self._parse_type_argument())
                self._consume_generic_gt()
            base_type = TypeRef(name=name, type_args=type_args, position=tok.position)

        # Создание массива: new Type[expr][] или new Type[]{...}
        if self._check_delimiter("["):
            dimensions: List[Optional[Expr]] = []
            while self._match_delimiter("["):
                if self._check_delimiter("]"):
                    self._advance()
                    dimensions.append(None)
                else:
                    dim_expr = self._parse_expression()
                    self._expect(TokenType.DELIMITER, "]", "Expected ']' after array size")
                    dimensions.append(dim_expr)
            initializer = self._parse_array_initializer() if self._check_delimiter("{") else None
            return NewArrayExpr(
                element_type=base_type,
                dimensions=dimensions,
                initializer=initializer,
                position=start_pos,
            )

        # Создание объекта: new Type(args) [{ anonymousMembers }]
        self._expect(TokenType.DELIMITER, "(", "Expected '(' or '[' after 'new'")
        args = self._parse_argument_list()
        self._expect(TokenType.DELIMITER, ")", "Expected ')' after constructor arguments")

        anon_members: Optional[List[ASTNode]] = None
        if self._match_delimiter("{"):
            anon_members = []
            while not self._at_end() and not self._check_delimiter("}"):
                if self._check_delimiter(";"):
                    self._advance()
                    continue
                anon_members.append(self._parse_class_member())
            self._expect(TokenType.DELIMITER, "}", "Expected '}' at end of anonymous class")

        return NewObjectExpr(
            type_ref=base_type,
            arguments=args,
            anonymous_members=anon_members,
            position=start_pos,
        )
