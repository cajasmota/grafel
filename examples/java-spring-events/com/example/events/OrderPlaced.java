package com.example.events;

public class OrderPlaced {
    private final String id;

    public OrderPlaced(String id) {
        this.id = id;
    }

    public String id() {
        return id;
    }
}
