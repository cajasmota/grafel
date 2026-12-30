package com.example.orders;

import org.springframework.amqp.rabbit.core.RabbitTemplate;

public class RabbitPublisher {
    private final RabbitTemplate rabbitTemplate;

    public RabbitPublisher(RabbitTemplate rabbitTemplate) {
        this.rabbitTemplate = rabbitTemplate;
    }

    public void publish(String body) {
        rabbitTemplate.convertAndSend("exchange", "routing.key", body);
    }

    public void dynamic(String exchange, String body) {
        rabbitTemplate.convertAndSend(exchange, "routing.key", body);
    }
}
