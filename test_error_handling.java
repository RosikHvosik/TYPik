// Test file with various errors for error handling demonstration

public class ErrorTest {
    // Valid code
    int valid = 42;
    
    // Unterminated string literal
    String bad = "This string is not closed
    
    // Valid code after error
    boolean flag = true;
    
    // Invalid character
    int x = 5 # This is not a Java comment
    
    // Unterminated character literal
    char c = 'x;
    
    // Invalid escape sequence in string
    String escaped = "Hello\qWorld";
    
    // Invalid escape sequence in char
    char badEscape = '\z';
    
    // Unterminated multi-line comment
    /* This comment is never closed
    int y = 10;
    
    // More valid code
    double pi = 3.14;
}
