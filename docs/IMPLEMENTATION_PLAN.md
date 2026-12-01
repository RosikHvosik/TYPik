# План реализации следующих этапов транслятора Java → Python

Транслятор строится по классической пятиэтапной архитектуре:

1. **Этап 1 — Лексический анализатор (`Lexer`)** *(реализован)*
2. **Этап 2 — Синтаксический анализатор (`Parser` + `AST`)** *(реализован)*
3. **Этап 3 — Семантический анализатор (`SemanticAnalyzer` + `SymbolTable` + `TypeChecker`)** *(реализован)*
4. **Этап 4 — Генератор промежуточного представления (`IR Generator`)** *(реализован)*
5. **Этап 5 — Генератор целевого кода Python (`Code Generator`)** *(реализован)*

---

## Этап 2: Синтаксический анализатор (Parser и AST)

### Цель
Преобразовать линейный поток токенов (`List[Token]`) от `Lexer` в структурированное абстрактное синтаксическое дерево (AST), проверяя соответствие грамматике Java и восстанавливаясь после синтаксических ошибок.

### Модули
- `src/ast_nodes.py` — иерархия узлов AST на базе `dataclass`:
  - **Программа и модули**: `Program`, `PackageDecl`, `ImportDecl`, `TypeRef`, `Annotation`
  - **Объявления**: `ClassDecl` (классы, интерфейсы, enum), `EnumConstant`, `FieldDecl`, `MethodDecl` (методы и конструкторы), `InitBlock`, `Param`, `VarDeclarator`
  - **Инструкции (Statements)**: `BlockStmt`, `VarDeclStmt`, `ExprStmt`, `IfStmt`, `WhileStmt`, `DoWhileStmt`, `ForStmt`, `ForEachStmt`, `SwitchStmt`, `SwitchCase`, `ReturnStmt`, `BreakStmt`, `ContinueStmt`, `ThrowStmt`, `TryStmt`, `CatchClause`, `AssertStmt`, `SynchronizedStmt`, `EmptyStmt`
  - **Выражения (Expressions)**: `LiteralExpr`, `IdentifierExpr`, `ThisExpr`, `SuperExpr`, `BinaryExpr`, `UnaryExpr`, `AssignExpr`, `TernaryExpr`, `CallExpr`, `MemberAccessExpr`, `IndexAccessExpr`, `NewObjectExpr`, `NewArrayExpr`, `ArrayInitExpr`, `CastExpr`, `InstanceOfExpr`
  - Утилиты сериализации (`ast_to_dict`) и текстового форматирования дерева (`format_ast`).
- `src/parser.py` — парсер методом рекурсивного спуска с разбором выражений по приоритетам операторов:
  - Отслеживание позиции каждого узла (`Position`)
  - Поддержка модификаторов доступа, аннотаций (`@Override`), массивов и обобщений (`List<String>`, в том числе расщепление `>>` в закрывающих скобках generics)
  - Приведение типов `(Type) expr` с безопасным откатом (lookahead), чтобы не путать со скобочными выражениями `(a + b)`
  - Восстановление после ошибок (panic-mode synchronization до `;`, `}`, ключевых слов объявлений/инструкций) и сбор всех ошибок в формате `Syntax error at {line}:{column}: {message}`

---

## Этап 3: Семантический анализатор (Semantic Analyzer)

### Цель
Проверить смысловую корректность программы по AST, построить иерархическую таблицу символов, вывести и проверить типы выражений, а также аннотировать узлы AST информацией о типах для последующей генерации IR/кода.

### Модули
- `src/semantic.py`:
  - **Система типов (`TypeInfo`, `TypeKind`)**:
    - Примитивы (`byte`, `short`, `int`, `long`, `float`, `double`, `char`, `boolean`, `void`)
    - Ссылочные типы (`String`, `Object`, пользовательские классы/интерфейсы/enum), массивы (`ArrayType`), специальный `null`, а также `UNKNOWN` (для предотвращения каскадных ошибок)
    - Правила совместимости, расширяющего приведения числовых типов и бинарных/унарных операций Java
  - **Таблица символов и области видимости (`Symbol`, `Scope`)**:
    - Вложенные области: `global` → `class` → `method` → `block` / `loop` / `switch`
    - Предзагруженные стандартные типы и объекты Java (`Object`, `String`, `System`, `System.out`, `Math`, `Exception`, `RuntimeException`, `List`, `ArrayList`, `Runnable`)
  - **Двухпроходный анализ (`SemanticAnalyzer`)**:
    1. **Проход 1 (Регистрация объявлений)**: сбор классов, интерфейсов, enum, полей, конструкторов и сигнатур методов; проверка дубликатов имён и циклического наследования.
    2. **Проход 2 (Анализ тел и проверка правил)**:
       - Разрешение имён переменных, полей, методов и типов (обнаружение необъявленных идентификаторов и дублирования локальных переменных/параметров в области видимости)
       - Проверка запрета изменения `final`-переменных и `final`-полей
       - Проверка совместимости типов при инициализации, присваивании (`=`, `+=`, ...), вызовах методов и возврате значений (`return`)
       - Проверка `boolean`-типа условий в `if`, `while`, `do-while`, `for`, `?:`, `assert`
       - Проверка контекста `break` (только в цикле или `switch`) и `continue` (только в цикле)
       - Проверка `static`-контекста (запрет `this`/`super` и прямого обращения к нестатическим членам)
       - Проверка наличия `return` на всех ветвях выполнения для не-`void` методов
       - Сбор ошибок в формате `Semantic error at {line}:{column}: {message}`

---

## Этап 4: Генератор промежуточного представления (IR Generator)

### Цель
Преобразовать типизированный AST и таблицу символов из этапа 3 в нормализованное промежуточное представление (IR), устраняющее неоднозначности Java-синтаксиса и подготавливающее программу к прямой генерации Python-кода на этапе 5.

### Модули
- `src/ir_nodes.py` — структурированные узлы IR:
  - `IRProgram`, `IRClass`, `IRField`, `IRMethod`, `IRParam`
  - Инструкции: `IRVarDecl`, `IRAssign`, `IRExprStmt`, `IRIf`, `IRWhile`, `IRDoWhile`, `IRForEach`, `IRSwitch`, `IRReturn`, `IRBreak`, `IRContinue`, `IRThrow`, `IRTry`
  - Типизированные выражения: `IRConst`, `IRVar`, `IRTemp`, `IRThis`, `IRSuper`, `IRBinaryOp`, `IRUnaryOp`, `IRCast`, `IRInstanceOf`, `IRCall`, `IRFieldAccess`, `IRArrayAccess`, `IRNewObject`, `IRNewArray`, `IRArrayLiteral`, `IRTernary`
  - Утилиты `ir_to_dict()` и `format_ir()` для JSON-экспорта и текстового листинга IR.
- `src/ir_generator.py` — генератор `IRGenerator`:
  - Явное разрешение неявных обращений к полям и методам класса (`x` → `this.x` или `ClassName.x`)
  - Разрешение перегрузки методов (уникальные `ir_name` для перегруженных методов)
  - Понижение `++`/`--` (в инструкциях и внутри выражений через временные переменные `_tN`)
  - Понижение составных присваиваний (`+=`, `-=`, ...) в `target = target op value`
  - Явная маркировка строковой конкатенации (`is_string_concat`) с вставкой `IRCast("String", ...)` для не-строковых операндов
  - Явная маркировка целочисленного деления (`is_int_div`)
  - Нормализация циклов `for (init; cond; update)` в `init` + `IRWhile(..., post_body=update)`
  - Классификация вызовов (`instance`, `static`, `super`, `builtin`)

---

## Этап 5: Генератор целевого кода Python (Code Generator)

### Цель
Преобразовать нормализованное промежуточное представление (`IRProgram`) в чистый, идиоматичный и исполняемый исходный код на Python 3.

### Модули
- `src/codegen.py` — класс `PythonCodeGenerator`:
  - Генерация классов, наследования, `enum` (`Enum`), полей класса и конструкторов (`__init__`, включая поддержку перегрузки конструкторов)
  - Трансляция статических методов (`@staticmethod`), блоков `static_init`, вложенных классов и точки входа `if __name__ == "__main__":`
  - Трансляция инструкций управления потоком (`if/elif/else`, `while`, `do-while`, `for` с корректной обработкой `continue`, `foreach`, `switch`, `try/except/finally`, `raise`, `assert`)
  - Отображение встроенных API Java (`System.out.println`, `String.*`, `List`/`ArrayList`, `Math.*`, `array.length`) на стандартные конструкции и модули Python
  - Корректная семантика целочисленного деления (`int(a / b)`), конкатенации строк (`str(...)`) и приведений типов.
