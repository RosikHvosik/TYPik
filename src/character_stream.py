"""
CharacterStream - управление потоком символов из исходного кода.

Этот модуль предоставляет класс CharacterStream для чтения символов
из исходного кода с отслеживанием текущей позиции (строка и столбец).
"""

from typing import Optional
from src.token import Position


class CharacterStream:
    """Управляет потоком символов из исходного кода"""
    
    def __init__(self, source: str):
        """
        Инициализация потока символов.
        
        Args:
            source: Исходный код для обработки
        """
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1
    
    def peek(self, offset: int = 0) -> Optional[str]:
        """
        Просмотр символа без продвижения позиции.
        
        Args:
            offset: Смещение относительно текущей позиции (по умолчанию 0)
        
        Returns:
            Символ на указанной позиции или None, если достигнут конец потока
        """
        pos = self.position + offset
        if pos < len(self.source):
            return self.source[pos]
        return None
    
    def advance(self) -> Optional[str]:
        """
        Продвижение на следующий символ.
        
        Returns:
            Текущий символ перед продвижением или None, если достигнут конец потока
        """
        if self.position >= len(self.source):
            return None
        
        char = self.source[self.position]
        self.position += 1
        
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        
        return char
    
    def get_position(self) -> Position:
        """
        Получение текущей позиции.
        
        Returns:
            Объект Position с текущими номерами строки и столбца
        """
        return Position(self.line, self.column)
    
    def is_at_end(self) -> bool:
        """
        Проверка достижения конца потока.
        
        Returns:
            True, если достигнут конец потока, иначе False
        """
        return self.position >= len(self.source)
