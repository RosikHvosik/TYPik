"""
Модульные тесты для CharacterStream.

Проверяет корректность чтения символов и отслеживания позиций.
Requirements: 1.2, 9.5
"""

import unittest
from src.character_stream import CharacterStream
from src.token import Position


class TestCharacterStreamBasics(unittest.TestCase):
    """Тесты базовой функциональности CharacterStream"""
    
    def test_empty_source(self):
        """Тест с пустым исходным кодом"""
        stream = CharacterStream("")
        assert stream.is_at_end()
        assert stream.peek() is None
        assert stream.advance() is None
    
    def test_single_character(self):
        """Тест с одним символом"""
        stream = CharacterStream("A")
        assert not stream.is_at_end()
        assert stream.peek() == "A"
        assert stream.advance() == "A"
        assert stream.is_at_end()
    
    def test_multiple_characters(self):
        """Тест с несколькими символами"""
        stream = CharacterStream("ABC")
        assert stream.advance() == "A"
        assert stream.advance() == "B"
        assert stream.advance() == "C"
        assert stream.is_at_end()


class TestCharacterStreamPeek(unittest.TestCase):
    """Тесты функции peek"""
    
    def test_peek_without_advance(self):
        """Тест peek без продвижения позиции"""
        stream = CharacterStream("ABC")
        assert stream.peek() == "A"
        assert stream.peek() == "A"  # Повторный peek возвращает тот же символ
        assert stream.peek(0) == "A"
    
    def test_peek_with_offset(self):
        """Тест peek с различными смещениями"""
        stream = CharacterStream("ABCDE")
        assert stream.peek(0) == "A"
        assert stream.peek(1) == "B"
        assert stream.peek(2) == "C"
        assert stream.peek(3) == "D"
        assert stream.peek(4) == "E"
        assert stream.peek(5) is None
    
    def test_peek_after_advance(self):
        """Тест peek после продвижения"""
        stream = CharacterStream("ABC")
        stream.advance()
        assert stream.peek() == "B"
        assert stream.peek(1) == "C"
        assert stream.peek(2) is None


class TestCharacterStreamPositions(unittest.TestCase):
    """Тесты отслеживания позиций"""
    
    def test_initial_position(self):
        """Тест начальной позиции"""
        stream = CharacterStream("test")
        pos = stream.get_position()
        assert pos.line == 1
        assert pos.column == 1
    
    def test_position_advance_single_line(self):
        """Тест позиций при продвижении в одной строке"""
        stream = CharacterStream("ABC")
        
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 1
        
        stream.advance()  # A
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 2
        
        stream.advance()  # B
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 3
        
        stream.advance()  # C
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 4
    
    def test_position_with_newline(self):
        """Тест позиций при переводе строки"""
        stream = CharacterStream("AB\nCD")
        
        stream.advance()  # A
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 2
        
        stream.advance()  # B
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 3
        
        stream.advance()  # \n
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 1
        
        stream.advance()  # C
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 2
        
        stream.advance()  # D
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 3
    
    def test_position_multiple_newlines(self):
        """Тест позиций с несколькими переводами строк"""
        stream = CharacterStream("A\n\nB")
        
        stream.advance()  # A
        pos = stream.get_position()
        assert pos.line == 1 and pos.column == 2
        
        stream.advance()  # \n
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 1
        
        stream.advance()  # \n
        pos = stream.get_position()
        assert pos.line == 3 and pos.column == 1
        
        stream.advance()  # B
        pos = stream.get_position()
        assert pos.line == 3 and pos.column == 2
    
    def test_position_empty_lines(self):
        """Тест позиций с пустыми строками"""
        stream = CharacterStream("\n\n\n")
        
        stream.advance()  # \n
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 1
        
        stream.advance()  # \n
        pos = stream.get_position()
        assert pos.line == 3 and pos.column == 1
        
        stream.advance()  # \n
        pos = stream.get_position()
        assert pos.line == 4 and pos.column == 1


class TestCharacterStreamEndOfStream(unittest.TestCase):
    """Тесты обработки конца потока"""
    
    def test_is_at_end_empty(self):
        """Тест is_at_end с пустым потоком"""
        stream = CharacterStream("")
        assert stream.is_at_end()
    
    def test_is_at_end_before_reading(self):
        """Тест is_at_end перед чтением"""
        stream = CharacterStream("A")
        assert not stream.is_at_end()
    
    def test_is_at_end_after_reading_all(self):
        """Тест is_at_end после чтения всех символов"""
        stream = CharacterStream("AB")
        stream.advance()
        stream.advance()
        assert stream.is_at_end()
    
    def test_advance_at_end(self):
        """Тест advance в конце потока"""
        stream = CharacterStream("A")
        stream.advance()
        assert stream.advance() is None
        assert stream.advance() is None  # Повторный вызов
    
    def test_peek_at_end(self):
        """Тест peek в конце потока"""
        stream = CharacterStream("A")
        stream.advance()
        assert stream.peek() is None
        assert stream.peek(0) is None
        assert stream.peek(1) is None


class TestCharacterStreamRealWorldScenarios(unittest.TestCase):
    """Тесты с реальными сценариями использования"""
    
    def test_java_code_snippet(self):
        """Тест с фрагментом Java кода"""
        source = "int x = 5;"
        stream = CharacterStream(source)
        
        chars = []
        while not stream.is_at_end():
            chars.append(stream.advance())
        
        assert "".join(chars) == source
    
    def test_multiline_java_code(self):
        """Тест с многострочным Java кодом"""
        source = "int x = 5;\nint y = 10;"
        stream = CharacterStream(source)
        
        # Читаем первую строку
        line1_chars = []
        while stream.peek() != '\n' and not stream.is_at_end():
            line1_chars.append(stream.advance())
        
        assert "".join(line1_chars) == "int x = 5;"
        
        # Пропускаем перевод строки
        stream.advance()
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 1
    
    def test_whitespace_handling(self):
        """Тест обработки пробельных символов"""
        source = "  \t\n  "
        stream = CharacterStream(source)
        
        assert stream.advance() == " "
        assert stream.advance() == " "
        assert stream.advance() == "\t"
        assert stream.advance() == "\n"
        
        pos = stream.get_position()
        assert pos.line == 2 and pos.column == 1
        
        assert stream.advance() == " "
        assert stream.advance() == " "
        assert stream.is_at_end()
