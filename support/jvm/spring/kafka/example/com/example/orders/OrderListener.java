package com.example.orders;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.kafka.annotation.KafkaListener;

public class OrderListener {
    private final ObjectMapper mapper = new ObjectMapper();
    @KafkaListener(topics = "orders.placed")
    public void onOrder(String payload) { }

    @KafkaListener(topics = "orders.events")
    public void onEvent(OrderEvent event) { }

    @KafkaListener(topics = "orders.json")
    public void onJson(String body) throws Exception {
        OrderEvent event = mapper.readValue(body, OrderEvent.class);
    }
}
