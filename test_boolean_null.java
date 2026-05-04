// Test file for boolean and null literals

public class BooleanNullTest {
    // Boolean fields
    private boolean isActive = true;
    private boolean isDeleted = false;
    
    // Null field
    private String name = null;
    private Object data = null;
    
    // Method with boolean return
    public boolean isValid() {
        if (name == null) {
            return false;
        }
        return true;
    }
    
    // Method with null check
    public boolean checkNull(Object obj) {
        return obj == null;
    }
    
    // Method with boolean logic
    public boolean complexCheck() {
        boolean result = true;
        if (isActive && !isDeleted) {
            result = true;
        } else {
            result = false;
        }
        return result;
    }
    
    // Ternary with boolean and null
    public String getValue() {
        return name != null ? name : "default";
    }
}
