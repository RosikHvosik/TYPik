// Comprehensive test of all literal types

public class LiteralsTest {
    // Integer literals
    int decimal = 42;
    int hex = 0xFF;
    int binary = 0b1010;
    int octal = 0777;
    long longValue = 100_000L;
    
    // Floating point literals
    float floatValue = 3.14f;
    double doubleValue = 2.718;
    double scientific = 1.5e10;
    
    // String literals
    String simple = "Hello, World!";
    String escaped = "Line1\nLine2\tTab";
    String unicode = "\u0048\u0065\u006C\u006C\u006F";
    String empty = "";
    
    // Character literals
    char letter = 'A';
    char digit = '0';
    char newline = '\n';
    char unicodeChar = '\u03B1';
    
    // Boolean literals
    boolean isTrue = true;
    boolean isFalse = false;
    
    // Null literal
    String nullString = null;
    Object nullObject = null;
    
    // Mixed expressions
    public void test() {
        if (isTrue && !isFalse) {
            System.out.println("Boolean test passed");
        }
        
        if (nullString == null) {
            System.out.println("Null test passed");
        }
        
        int sum = 10 + 20 + 0x10;
        float result = 3.14f * 2.0f;
    }
}
