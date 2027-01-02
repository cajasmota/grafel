package com.example.sns;

public class OrderService {
    private final Sender sender;

    public OrderService(Sender sender) {
        this.sender = sender;
    }

    public void place(OrderEvent event) {
        Envelope<OrderEvent> envelope = new Envelope<OrderEvent>(event);
        sender.send(envelope);
    }

    public void placeDirect(OrderEvent event) {
        sender.send(new Envelope<OrderEvent>(event));
    }

    public void placeUnknown(Envelope<?> envelope) {
        sender.sendRaw(envelope);
    }
}
