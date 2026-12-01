// Comprehensive test file for Java lexer
// This file tests all major features

package com.example.test;

import java.util.*;
import java.io.File;

/**
 * Multi-line comment
 * Testing all Java features
 */
public class ComprehensiveTest extends BaseClass implements Runnable {
    // Keywords and identifiers
    private static final int MAX_VALUE = 100;
    protected volatile boolean isActive = true;
    public transient String name = null;
    
    // Numeric literals
    int decimal = 42;
    int hex = 0xDEADBEEF;
    int binary = 0b11110000;
    int octal = 0777;
    long longVal = 100_000_000L;
    float floatVal = 3.14159f;
    double doubleVal = 2.71828;
    double scientific = 1.5e-10;
    
    // String and char literals
    String simple = "Hello, World!";
    String escaped = "Line1\nLine2\tTab\rReturn\\Backslash\"Quote";
    String unicode = "Greek: \u03B1\u03B2\u03B3";
    char letter = 'A';
    char newline = '\n';
    char unicodeChar = '\u0041';
    
    // Boolean and null
    boolean isTrue = true;
    boolean isFalse = false;
    Object nullObj = null;
    
    // Operators - arithmetic
    public void arithmeticOps() {
        int a = 10 + 5 - 3 * 2 / 4 % 3;
        a++;
        ++a;
        a--;
        --a;
    }
    
    // Operators - comparison and logical
    public boolean logicalOps(int x, int y) {
        return (x == y) || (x != y) && (x < y) || (x > y) && (x <= y) || (x >= y) && !false;
    }
    
    // Operators - bitwise
    public int bitwiseOps(int a, int b) {
        return (a & b) | (a ^ b) | (~a) | (a << 2) | (a >> 2) | (a >>> 2);
    }
    
    // Operators - assignment
    public void assignmentOps() {
        int x = 10;
        x += 5;
        x -= 3;
        x *= 2;
        x /= 4;
        x %= 3;
        x &= 0xFF;
        x |= 0x0F;
        x ^= 0xF0;
        x <<= 1;
        x >>= 1;
        x >>>= 1;
    }
    
    // Ternary operator
    public int ternary(int a, int b) {
        return (a > b) ? a : b;
    }
    
    // Member access
    public void memberAccess() {
        String s = "test";
        int len = s.length();
        System.out.println(s);
    }
    
    // Delimiters
    public void delimiters() {
        int[] array = {1, 2, 3};
        List<String> list = new ArrayList<>();
        @Override
        void method(int x, int y) {
            if (x > 0) {
                System.out.println("positive");
            }
        }
    }
    
    // Control flow
    public void controlFlow() {
        for (int i = 0; i < 10; i++) {
            if (i % 2 == 0) {
                continue;
            }
            while (i > 5) {
                break;
            }
        }
        
        switch (i) {
            case 1:
                return;
            default:
                throw new Exception();
        }
        
        try {
            doSomething();
        } catch (Exception e) {
            // Handle error
        } finally {
            cleanup();
        }
    }
    
    // Nested structures
    public class InnerClass {
        private enum Status { ACTIVE, INACTIVE }
        
        public synchronized void method() {
            assert condition : "message";
        }
    }
}
