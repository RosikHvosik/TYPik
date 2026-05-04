// Тестовый файл для демонстрации всех операторов Java

public class OperatorTest {
    public static void main(String[] args) {
        // Арифметические операторы
        int a = 10 + 5;
        int b = 10 - 5;
        int c = 10 * 5;
        int d = 10 / 5;
        int e = 10 % 3;
        int f = ++a;
        int g = a++;
        int h = --b;
        int i = b--;
        
        // Операторы сравнения
        boolean eq = (a == b);
        boolean ne = (a != b);
        boolean lt = (a < b);
        boolean gt = (a > b);
        boolean le = (a <= b);
        boolean ge = (a >= b);
        
        // Логические операторы
        boolean and = (a > 0) && (b > 0);
        boolean or = (a > 0) || (b > 0);
        boolean not = !(a > 0);
        
        // Побитовые операторы
        int bitAnd = a & b;
        int bitOr = a | b;
        int bitXor = a ^ b;
        int bitNot = ~a;
        int leftShift = a << 2;
        int rightShift = a >> 2;
        int unsignedRightShift = a >>> 2;
        
        // Операторы присваивания
        a = 10;
        a += 5;
        a -= 3;
        a *= 2;
        a /= 4;
        a %= 3;
        a &= 0xFF;
        a |= 0x0F;
        a ^= 0xF0;
        a <<= 1;
        a >>= 1;
        a >>>= 1;
        
        // Тернарный оператор
        int max = (a > b) ? a : b;
        
        // Оператор доступа
        String str = "Hello";
        int len = str.length();
        
        // Комбинированные выражения
        int result = (a + b) * (c - d) / (e % 3);
        boolean complex = (a > b) && (c < d) || !(e == f);
    }
}
