package com.example.sns;

public class Archive {
    public <T> void store(Envelope<T> envelope) {
        System.out.println("Archived " + envelope);
    }

    public void keep(OrderEvent event) {
        store(new Envelope<OrderEvent>(event));
    }
}
