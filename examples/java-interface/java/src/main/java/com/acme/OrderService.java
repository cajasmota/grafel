package com.acme;

public interface OrderService {
    void place(Order order);
    void cancel(Order order);
}
