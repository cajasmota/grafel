package com.example.sqs;

public class OrderEvent {
    private final String id;

    public OrderEvent(String id) {
        this.id = id;
    }

    public String id() {
        return id;
    }
}
