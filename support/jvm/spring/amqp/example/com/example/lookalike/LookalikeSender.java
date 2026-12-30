package com.example.lookalike;

import com.example.orders.MessageSender;

public class LookalikeSender {
    private final RabbitTemplate rabbitTemplate = new RabbitTemplate();
    private final MessageSender sender = new MessageSender();

    public void lookalike() {
        rabbitTemplate.convertAndSend("fake.exchange", "fake.key", "value");
        sender.convertAndSend("fake.local", "fake.key", "value");
    }
}
