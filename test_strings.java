// Тестовый файл для демонстрации строковых и символьных литералов

public class StringDemo {
    public static void main(String[] args) {
        // Простые строки
        String greeting = "Hello, World!";
        String name = "Java";
        String empty = "";
        
        // Строки с escape-последовательностями
        String multiline = "Line1\nLine2\nLine3";
        String tabbed = "Column1\tColumn2\tColumn3";
        String quoted = "He said: \"Hello!\"";
        String backslash = "Path: C:\\Users\\Name";
        
        // Символьные литералы
        char letter = 'A';
        char digit = '0';
        char newline = '\n';
        char tab = '\t';
        char quote = '\'';
        
        // Unicode символы
        String unicode = "Unicode: \u0041\u0042\u0043";
        char alpha = '\u03B1';
        char beta = '\u03B2';
    }
}
