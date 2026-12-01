package com.example.shop;

import java.util.ArrayList;
import java.util.List;

/**
 * Пример валидной Java-программы для демонстрации этапов 1-3:
 * лексического, синтаксического и семантического анализа.
 */
public class OrderProcessor {
    private static final double TAX_RATE = 0.2;
    private String customerName;
    private int[] quantities;

    public OrderProcessor(String customerName, int[] quantities) {
        this.customerName = customerName;
        this.quantities = quantities;
    }

    public double calculateTotal(double unitPrice) {
        double subtotal = 0.0;
        for (int qty : quantities) {
            if (qty > 0) {
                subtotal += qty * unitPrice;
            }
        }
        return subtotal * (1.0 + TAX_RATE);
    }

    public void printSummary(double unitPrice) {
        double total = calculateTotal(unitPrice);
        String label = total > 100.0 ? "VIP" : "Standard";
        System.out.println(customerName + " [" + label + "]: " + total);
    }

    public static void main(String[] args) {
        int[] items = {2, 5, 1};
        OrderProcessor processor = new OrderProcessor("Alice", items);
        processor.printSummary(15.5);

        List<String> notes = new ArrayList<>();
        notes.add("processed");
        System.out.println("Notes count: " + notes.size());
    }
}
