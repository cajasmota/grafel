package com.example.orders;

import org.springframework.amqp.rabbit.annotation.RabbitListener;

public class OrdersListener {
    private String dynamicQueue;

    @RabbitListener(queues = "orders")
    public void onOrder(String payload) { }

    @RabbitListener(queues = dynamicQueue)
    public void onDynamic(String payload) { }
}
