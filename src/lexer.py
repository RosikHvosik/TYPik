"""
Lexer - лексический анализатор для Java.

Этот модуль предоставляет класс Lexer для токенизации исходного кода Java.
"""

from typing import List
from src.token import Token, TokenType, Position
from src.character_stream import CharacterStream


class ErrorHandler:
    """Обработчик ошибок лексического анализа"""
    
    def __init__(self):
        self.errors: List[str] = []
    
    def report_error(self, message: str, position: Position):
        """
        Сообщить об ошибке лексического анализа.
        
        Args:
            message: Описание ошибки
            position: Позиция ошибки в исходном коде
        """
        error_msg = f"Lexical error at {position}: {message}"
        self.errors.append(error_msg)
    
    def has_errors(self) -> bool:
        """Проверить наличие ошибок"""
        return len(self.errors) > 0
    
    def get_errors(self) -> List[str]:
        """Получить список всех ошибок"""
        return self.errors.copy()
    
    def clear_errors(self):
        """Очистить список ошибок"""
        self.errors.clear()


class Lexer:
    """Лексический анализатор для Java"""
    
    # Все 50 ключевых слов Java
    KEYWORDS = {
        'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch',
        'char', 'class', 'const', 'continue', 'default', 'do', 'double',
        'else', 'enum', 'extends', 'final', 'finally', 'float', 'for',
        'goto', 'if', 'implements', 'import', 'instanceof', 'int',
        'interface', 'long', 'native', 'new', 'package', 'private',
        'protected', 'public', 'return', 'short', 'static', 'strictfp',
        'super', 'switch', 'synchronized', 'this', 'throw', 'throws',
        'transient', 'try', 'void', 'volatile', 'while'
    }
    
    def __init__(self, source: str):
        """
        Инициализация лексического анализатора.
        
        Args:
            source: Исходный код Java для токенизации
        """
        self.stream = CharacterStream(source)
        self.tokens: List[Token] = []
        self.error_handler = ErrorHandler()
    
    def tokenize(self) -> List[Token]:
        """
        Выполнить токенизацию исходного кода.
        
        Returns:
            Список токенов, включая EOF токен в конце
        """
        while not self.stream.is_at_end():
            self._skip_whitespace()
            if self.stream.is_at_end():
                break
            self._scan_token()
        
        # Добавить EOF токен
        self.tokens.append(Token(
            TokenType.EOF,
            "",
            None,
            self.stream.get_position()
        ))
        
        return self.tokens
    
    def get_errors(self) -> List[str]:
        """
        Получить список всех ошибок лексического анализа.
        
        Returns:
            Список сообщений об ошибках
        """
        return self.error_handler.get_errors()
    
    def has_errors(self) -> bool:
        """
        Проверить наличие ошибок.
        
        Returns:
            True если есть ошибки, False иначе
        """
        return self.error_handler.has_errors()
    
    def _scan_token(self):
        """Сканирование одного токена"""
        char = self.stream.peek()
        
        if char is None:
            return
        
        # Идентификаторы и ключевые слова
        if char.isalpha() or char in ('_', '$'):
            self._scan_identifier_or_keyword()
        # Числовые литералы
        elif char.isdigit():
            self._scan_number()
        # Числа, начинающиеся с точки (.5)
        elif char == '.' and self.stream.peek(1) and self.stream.peek(1).isdigit():
            self._scan_floating_point_from_dot()
        # Строковые литералы
        elif char == '"':
            self._scan_string()
        # Символьные литералы
        elif char == "'":
            self._scan_char()
        else:
            # Операторы и разделители
            self._scan_operator_or_delimiter()
    
    def _scan_identifier_or_keyword(self):
        """Сканирование идентификатора или ключевого слова"""
        start_pos = self.stream.get_position()
        lexeme = ""
        
        # Первый символ: буква, подчеркивание или знак доллара
        char = self.stream.peek()
        while char and (char.isalnum() or char in ('_', '$')):
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
        
        # Проверить, является ли это булевым литералом
        if lexeme == 'true':
            token_type = TokenType.BOOLEAN_LITERAL
            value = True
        elif lexeme == 'false':
            token_type = TokenType.BOOLEAN_LITERAL
            value = False
        # Проверить, является ли это null литералом
        elif lexeme == 'null':
            token_type = TokenType.NULL_LITERAL
            value = None
        # Проверить, является ли это ключевым словом
        elif lexeme in self.KEYWORDS:
            token_type = TokenType.KEYWORD
            value = lexeme
        else:
            token_type = TokenType.IDENTIFIER
            value = lexeme
        
        self.tokens.append(Token(
            token_type,
            lexeme,
            value,
            start_pos
        ))
    
    def _skip_whitespace(self):
        """Пропуск пробельных символов и комментариев"""
        while True:
            char = self.stream.peek()
            
            # Пропуск пробельных символов
            if char and char.isspace():
                self.stream.advance()
                continue
            
            # Проверка на комментарии
            if char == '/':
                next_char = self.stream.peek(1)
                
                # Однострочный комментарий //
                if next_char == '/':
                    self._skip_single_line_comment()
                    continue
                
                # Многострочный комментарий /* */
                elif next_char == '*':
                    self._skip_multi_line_comment()
                    continue
            
            # Если не пробел и не комментарий, выходим
            break
    
    def _skip_single_line_comment(self):
        """Пропуск однострочного комментария //"""
        # Пропускаем //
        self.stream.advance()
        self.stream.advance()
        
        # Читаем до конца строки
        char = self.stream.peek()
        while char and char != '\n':
            self.stream.advance()
            char = self.stream.peek()
        
        # Пропускаем перевод строки (если есть)
        if char == '\n':
            self.stream.advance()
    
    def _skip_multi_line_comment(self):
        """Пропуск многострочного комментария /* */"""
        start_pos = self.stream.get_position()
        
        # Пропускаем /*
        self.stream.advance()
        self.stream.advance()
        
        # Ищем закрывающий */
        while not self.stream.is_at_end():
            char = self.stream.peek()
            
            if char == '*' and self.stream.peek(1) == '/':
                # Нашли закрывающий */
                self.stream.advance()
                self.stream.advance()
                return
            
            self.stream.advance()
        
        # Если дошли до конца файла без закрывающего */
        self.error_handler.report_error("Unterminated multi-line comment", start_pos)
    
    def _scan_number(self):
        """Сканирование числового литерала"""
        start_pos = self.stream.get_position()
        lexeme = ""
        
        # Проверка на специальные префиксы
        if self.stream.peek() == '0':
            lexeme += self.stream.advance()
            next_char = self.stream.peek()
            
            # Шестнадцатеричный литерал (0x, 0X)
            if next_char and next_char in ('x', 'X'):
                lexeme += self.stream.advance()
                return self._scan_hex_number(start_pos, lexeme)
            
            # Двоичный литерал (0b, 0B)
            elif next_char and next_char in ('b', 'B'):
                lexeme += self.stream.advance()
                return self._scan_binary_number(start_pos, lexeme)
            
            # Восьмеричный или десятичный с плавающей точкой
            elif next_char and (next_char.isdigit() or next_char == '_'):
                return self._scan_octal_or_decimal(start_pos, lexeme)
            
            # Просто 0 или 0 с суффиксом или плавающая точка
            else:
                return self._scan_decimal_continuation(start_pos, lexeme)
        
        # Обычный десятичный литерал
        else:
            return self._scan_decimal_number(start_pos, lexeme)
    
    def _scan_hex_number(self, start_pos: Position, lexeme: str):
        """Сканирование шестнадцатеричного числа"""
        # Читаем hex цифры (0-9, a-f, A-F) и подчеркивания
        has_digits = False
        char = self.stream.peek()
        
        while char and (char in '0123456789abcdefABCDEF_'):
            if char != '_':
                has_digits = True
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
        
        # Проверка суффикса L/l
        if char and char in ('L', 'l'):
            lexeme += char
            self.stream.advance()
        
        # Удаляем подчеркивания для интерпретации
        clean_lexeme = lexeme.replace('_', '')
        
        # Интерпретируем значение
        try:
            if has_digits:
                # Убираем 0x/0X и L/l для парсинга
                hex_part = clean_lexeme[2:].rstrip('Ll')
                value = int(hex_part, 16) if hex_part else 0
            else:
                value = None  # Ошибка: нет цифр после 0x
        except ValueError:
            value = None
        
        self.tokens.append(Token(
            TokenType.INTEGER_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_binary_number(self, start_pos: Position, lexeme: str):
        """Сканирование двоичного числа"""
        # Читаем двоичные цифры (0-1) и подчеркивания
        has_digits = False
        char = self.stream.peek()
        
        while char and (char in '01_'):
            if char != '_':
                has_digits = True
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
        
        # Проверка суффикса L/l
        if char and char in ('L', 'l'):
            lexeme += char
            self.stream.advance()
        
        # Удаляем подчеркивания для интерпретации
        clean_lexeme = lexeme.replace('_', '')
        
        # Интерпретируем значение
        try:
            if has_digits:
                # Убираем 0b/0B и L/l для парсинга
                bin_part = clean_lexeme[2:].rstrip('Ll')
                value = int(bin_part, 2) if bin_part else 0
            else:
                value = None  # Ошибка: нет цифр после 0b
        except ValueError:
            value = None
        
        self.tokens.append(Token(
            TokenType.INTEGER_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_octal_or_decimal(self, start_pos: Position, lexeme: str):
        """Сканирование восьмеричного числа или десятичного с плавающей точкой"""
        # Читаем цифры и подчеркивания
        char = self.stream.peek()
        
        while char and (char.isdigit() or char == '_'):
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
        
        # Проверка на плавающую точку или экспоненту
        if char and (char == '.' or char in ('e', 'E')):
            return self._scan_floating_point_continuation(start_pos, lexeme)
        
        # Проверка суффикса L/l
        if char and char in ('L', 'l'):
            lexeme += char
            self.stream.advance()
        
        # Удаляем подчеркивания для интерпретации
        clean_lexeme = lexeme.replace('_', '')
        
        # Интерпретируем как восьмеричное число
        try:
            # Убираем L/l для парсинга
            oct_part = clean_lexeme.rstrip('Ll')
            value = int(oct_part, 8)
        except ValueError:
            value = None
        
        self.tokens.append(Token(
            TokenType.INTEGER_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_decimal_continuation(self, start_pos: Position, lexeme: str):
        """Продолжение сканирования после начального 0"""
        char = self.stream.peek()
        
        # Проверка на плавающую точку
        if char == '.':
            return self._scan_floating_point_continuation(start_pos, lexeme)
        
        # Проверка на экспоненту
        if char and char in ('e', 'E'):
            return self._scan_floating_point_continuation(start_pos, lexeme)
        
        # Проверка на суффиксы float/double
        if char and char in ('f', 'F', 'd', 'D'):
            lexeme += char
            self.stream.advance()
            value = 0.0
            self.tokens.append(Token(
                TokenType.FLOATING_POINT_LITERAL,
                lexeme,
                value,
                start_pos
            ))
            return
        
        # Проверка суффикса L/l
        if char and char in ('L', 'l'):
            lexeme += char
            self.stream.advance()
        
        # Просто 0
        self.tokens.append(Token(
            TokenType.INTEGER_LITERAL,
            lexeme,
            0,
            start_pos
        ))
    
    def _scan_decimal_number(self, start_pos: Position, lexeme: str):
        """Сканирование десятичного числа"""
        # Читаем цифры и подчеркивания
        char = self.stream.peek()
        
        while char and (char.isdigit() or char == '_'):
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
        
        # Проверка на плавающую точку или экспоненту
        if char and (char == '.' or char in ('e', 'E')):
            return self._scan_floating_point_continuation(start_pos, lexeme)
        
        # Проверка суффикса L/l
        if char and char in ('L', 'l'):
            lexeme += char
            self.stream.advance()
        
        # Удаляем подчеркивания для интерпретации
        clean_lexeme = lexeme.replace('_', '')
        
        # Интерпретируем значение
        try:
            # Убираем L/l для парсинга
            dec_part = clean_lexeme.rstrip('Ll')
            value = int(dec_part)
        except ValueError:
            value = None
        
        self.tokens.append(Token(
            TokenType.INTEGER_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_floating_point_continuation(self, start_pos: Position, lexeme: str):
        """Продолжение сканирования числа с плавающей точкой"""
        char = self.stream.peek()
        
        # Обработка десятичной точки
        if char == '.':
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
            
            # Читаем цифры после точки
            while char and (char.isdigit() or char == '_'):
                lexeme += char
                self.stream.advance()
                char = self.stream.peek()
        
        # Обработка экспоненты
        if char and char in ('e', 'E'):
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
            
            # Опциональный знак
            if char and char in ('+', '-'):
                lexeme += char
                self.stream.advance()
                char = self.stream.peek()
            
            # Читаем цифры экспоненты
            while char and (char.isdigit() or char == '_'):
                lexeme += char
                self.stream.advance()
                char = self.stream.peek()
        
        # Проверка суффикса F/f/D/d
        if char and char in ('f', 'F', 'd', 'D'):
            lexeme += char
            self.stream.advance()
        
        # Удаляем подчеркивания для интерпретации
        clean_lexeme = lexeme.replace('_', '')
        
        # Интерпретируем значение
        try:
            # Убираем суффиксы для парсинга
            float_part = clean_lexeme.rstrip('fFdD')
            value = float(float_part)
        except ValueError:
            value = None
        
        self.tokens.append(Token(
            TokenType.FLOATING_POINT_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_floating_point_from_dot(self):
        """Сканирование числа с плавающей точкой, начинающегося с точки"""
        start_pos = self.stream.get_position()
        lexeme = ""
        
        # Читаем точку
        lexeme += self.stream.advance()
        char = self.stream.peek()
        
        # Читаем цифры после точки
        while char and (char.isdigit() or char == '_'):
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
        
        # Обработка экспоненты
        if char and char in ('e', 'E'):
            lexeme += char
            self.stream.advance()
            char = self.stream.peek()
            
            # Опциональный знак
            if char and char in ('+', '-'):
                lexeme += char
                self.stream.advance()
                char = self.stream.peek()
            
            # Читаем цифры экспоненты
            while char and (char.isdigit() or char == '_'):
                lexeme += char
                self.stream.advance()
                char = self.stream.peek()
        
        # Проверка суффикса F/f/D/d
        if char and char in ('f', 'F', 'd', 'D'):
            lexeme += char
            self.stream.advance()
        
        # Удаляем подчеркивания для интерпретации
        clean_lexeme = lexeme.replace('_', '')
        
        # Интерпретируем значение
        try:
            # Убираем суффиксы для парсинга
            float_part = clean_lexeme.rstrip('fFdD')
            value = float(float_part)
        except ValueError:
            value = None
        
        self.tokens.append(Token(
            TokenType.FLOATING_POINT_LITERAL,
            lexeme,
            value,
            start_pos
        ))

    def _scan_string(self):
        """Сканирование строкового литерала"""
        start_pos = self.stream.get_position()
        lexeme = ""
        value = ""
        
        # Читаем открывающую кавычку
        lexeme += self.stream.advance()  # "
        
        char = self.stream.peek()
        while char and char != '"' and char != '\n':
            if char == '\\':
                # Обработка escape-последовательности
                lexeme += char
                self.stream.advance()
                escaped_char = self.stream.peek()
                
                if escaped_char:
                    lexeme += escaped_char
                    self.stream.advance()
                    
                    # Интерпретация escape-последовательности
                    if escaped_char == 'n':
                        value += '\n'
                    elif escaped_char == 't':
                        value += '\t'
                    elif escaped_char == 'r':
                        value += '\r'
                    elif escaped_char == '\\':
                        value += '\\'
                    elif escaped_char == '"':
                        value += '"'
                    elif escaped_char == "'":
                        value += "'"
                    elif escaped_char == 'b':
                        value += '\b'
                    elif escaped_char == 'f':
                        value += '\f'
                    elif escaped_char == 'u':
                        # Unicode escape-последовательность \uXXXX
                        unicode_value = self._scan_unicode_escape(lexeme)
                        if unicode_value is not None:
                            lexeme = unicode_value[0]
                            value += unicode_value[1]
                        else:
                            # Ошибка в unicode последовательности
                            self.error_handler.report_error(
                                f"Invalid unicode escape sequence in string literal",
                                start_pos
                            )
                            value += '\\u'
                    else:
                        # Неизвестная escape-последовательность
                        self.error_handler.report_error(
                            f"Invalid escape sequence '\\{escaped_char}' in string literal",
                            start_pos
                        )
                        value += escaped_char
                else:
                    # Escape в конце строки
                    break
            else:
                lexeme += char
                value += char
                self.stream.advance()
            
            char = self.stream.peek()
        
        # Проверка закрывающей кавычки
        if char == '"':
            lexeme += self.stream.advance()
        else:
            # Незакрытая строка - ошибка
            self.error_handler.report_error("Unterminated string literal", start_pos)
        
        self.tokens.append(Token(
            TokenType.STRING_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_char(self):
        """Сканирование символьного литерала"""
        start_pos = self.stream.get_position()
        lexeme = ""
        value = None
        
        # Читаем открывающую кавычку
        lexeme += self.stream.advance()  # '
        
        char = self.stream.peek()
        if char and char != "'" and char != '\n':
            if char == '\\':
                # Обработка escape-последовательности
                lexeme += char
                self.stream.advance()
                escaped_char = self.stream.peek()
                
                if escaped_char:
                    lexeme += escaped_char
                    self.stream.advance()
                    
                    # Интерпретация escape-последовательности
                    if escaped_char == 'n':
                        value = '\n'
                    elif escaped_char == 't':
                        value = '\t'
                    elif escaped_char == 'r':
                        value = '\r'
                    elif escaped_char == '\\':
                        value = '\\'
                    elif escaped_char == '"':
                        value = '"'
                    elif escaped_char == "'":
                        value = "'"
                    elif escaped_char == 'b':
                        value = '\b'
                    elif escaped_char == 'f':
                        value = '\f'
                    elif escaped_char == 'u':
                        # Unicode escape-последовательность \uXXXX
                        unicode_value = self._scan_unicode_escape(lexeme)
                        if unicode_value is not None:
                            lexeme = unicode_value[0]
                            value = unicode_value[1]
                        else:
                            # Ошибка в unicode последовательности
                            self.error_handler.report_error(
                                f"Invalid unicode escape sequence in character literal",
                                start_pos
                            )
                            value = 'u'
                    else:
                        # Неизвестная escape-последовательность
                        self.error_handler.report_error(
                            f"Invalid escape sequence '\\{escaped_char}' in character literal",
                            start_pos
                        )
                        value = escaped_char
            else:
                lexeme += char
                value = char
                self.stream.advance()
        
        # Проверка закрывающей кавычки
        char = self.stream.peek()
        if char == "'":
            lexeme += self.stream.advance()
        else:
            # Незакрытый символьный литерал - ошибка
            self.error_handler.report_error("Unterminated character literal", start_pos)
        
        self.tokens.append(Token(
            TokenType.CHAR_LITERAL,
            lexeme,
            value,
            start_pos
        ))
    
    def _scan_unicode_escape(self, current_lexeme: str) -> tuple:
        r"""
        Сканирование Unicode escape-последовательности \uXXXX
        
        Returns:
            Tuple (lexeme, value) или None если ошибка
        """
        lexeme = current_lexeme
        hex_digits = ""
        
        # Читаем 4 шестнадцатеричные цифры
        for _ in range(4):
            char = self.stream.peek()
            if char and char in '0123456789abcdefABCDEF':
                hex_digits += char
                lexeme += char
                self.stream.advance()
            else:
                # Недостаточно hex цифр
                return None
        
        # Преобразуем в символ
        try:
            code_point = int(hex_digits, 16)
            value = chr(code_point)
            return (lexeme, value)
        except (ValueError, OverflowError):
            return None
    
    def _scan_operator_or_delimiter(self):
        """Сканирование оператора или разделителя с принципом максимального захвата"""
        start_pos = self.stream.get_position()
        char = self.stream.peek()
        
        if char is None:
            return
        
        # Разделители (однозначные символы)
        if char in '(){}[];,@':
            lexeme = char
            self.stream.advance()
            self.tokens.append(Token(
                TokenType.DELIMITER,
                lexeme,
                lexeme,
                start_pos
            ))
            return
        
        # Операторы - используем принцип максимального захвата
        # Проверяем четырехсимвольный оператор >>>=
        four_char = char + (self.stream.peek(1) or '') + (self.stream.peek(2) or '') + (self.stream.peek(3) or '')
        
        if four_char == '>>>=':
            lexeme = four_char
            self.stream.advance()
            self.stream.advance()
            self.stream.advance()
            self.stream.advance()
            self.tokens.append(Token(
                TokenType.OPERATOR,
                lexeme,
                lexeme,
                start_pos
            ))
            return
        
        # Проверяем трехсимвольные операторы
        three_char = char + (self.stream.peek(1) or '') + (self.stream.peek(2) or '')
        
        if three_char in ('>>>', '<<=', '>>='):
            lexeme = three_char
            self.stream.advance()
            self.stream.advance()
            self.stream.advance()
            self.tokens.append(Token(
                TokenType.OPERATOR,
                lexeme,
                lexeme,
                start_pos
            ))
            return
        
        # Проверяем двухсимвольные операторы
        two_char = char + (self.stream.peek(1) or '')
        
        if two_char in ('++', '--', '==', '!=', '<=', '>=', '&&', '||', 
                        '<<', '>>', '+=', '-=', '*=', '/=', '%=', 
                        '&=', '|=', '^='):
            lexeme = two_char
            self.stream.advance()
            self.stream.advance()
            self.tokens.append(Token(
                TokenType.OPERATOR,
                lexeme,
                lexeme,
                start_pos
            ))
            return
        
        # Односимвольные операторы
        if char in '+-*/%<>=!&|^~.?:':
            lexeme = char
            self.stream.advance()
            
            # Определяем тип токена
            # Точка может быть оператором доступа или частью числа
            # Здесь мы обрабатываем её как оператор, так как числа с точкой
            # обрабатываются в _scan_number
            token_type = TokenType.OPERATOR
            
            self.tokens.append(Token(
                token_type,
                lexeme,
                lexeme,
                start_pos
            ))
            return
        
        # Неизвестный символ - сообщаем об ошибке и пропускаем
        self.error_handler.report_error(f"Invalid character '{char}'", start_pos)
        self.stream.advance()
