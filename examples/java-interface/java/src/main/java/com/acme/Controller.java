package com.acme;

public class Controller {
    private final OrderService orders;
    private final Notifier notifier;

    public Controller(OrderService orders, Notifier notifier) {
        this.orders = orders;
        this.notifier = notifier;
    }

    public void submit(Order order, String to) {
        orders.place(order);
        notifier.notify(to, "placed");
    }
}
