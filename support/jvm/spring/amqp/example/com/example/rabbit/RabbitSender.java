package com.example.rabbit;

import org.springframework.amqp.rabbit.core.RabbitTemplate;

public class RabbitSender {
    private RabbitTemplate template;

    public void toExchange(OrderEvent event) {
        template.convertAndSend("orders.exchange", "orders.key", event);
    }

    public void toQueue(OrderEvent event) {
        template.convertAndSend("orders.queue", event);
    }
}
