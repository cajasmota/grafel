package com.example.lookalike;

import com.example.orders.MessageSender;

public class LookalikeSender {
    private final KafkaTemplate kafkaTemplate = new KafkaTemplate();
    private final MessageSender sender = new MessageSender();

    public void lookalike() {
        kafkaTemplate.send("fake.orders", "value");
        sender.send("fake.local", "value");
    }
}
