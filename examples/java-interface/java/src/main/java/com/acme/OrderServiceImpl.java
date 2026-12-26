package com.acme;

public class OrderServiceImpl implements OrderService {
    private final Archive archive;

    public OrderServiceImpl(Archive archive) {
        this.archive = archive;
    }

    public void place(Order order) {
        archive.write(order);
    }

    public void cancel(Order order) {
        archive.remove(order);
    }
}
