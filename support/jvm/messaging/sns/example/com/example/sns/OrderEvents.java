package com.example.sns;

public class OrderEvents extends BaseEvents {
    public OrderEvents(Sender sender) {
        super(sender);
    }

    public void announce(OrderEvent event) {
        publish(new Envelope<OrderEvent>(event));
    }

    public void announceOther(OrderEvent event) {
        publishOther(new Envelope<OrderEvent>(event));
    }
}
