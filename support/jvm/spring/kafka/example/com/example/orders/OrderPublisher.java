package com.example.orders;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.kafka.core.KafkaTemplate;

public class OrderPublisher {
    private final KafkaTemplate<String, String> kafkaTemplate;
    private final ObjectMapper mapper = new ObjectMapper();

    public OrderPublisher(KafkaTemplate<String, String> kafkaTemplate) {
        this.kafkaTemplate = kafkaTemplate;
    }

    public void publish() {
        kafkaTemplate.send("orders", "id", "value");
    }

    public void dynamic(String topic) {
        kafkaTemplate.send(topic, "id", "value");
    }

    public void publishEvent(OrderEvent event) {
        kafkaTemplate.send("orders.events", "id", mapper.writeValueAsString(event));
    }

    public void publishObject(OrderEvent event) {
        kafkaTemplate.send("orders.objects", "id", event);
    }
}
