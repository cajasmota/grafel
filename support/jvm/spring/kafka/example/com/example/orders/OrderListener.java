package com.example.orders;

import org.springframework.kafka.annotation.KafkaListener;

public class OrderListener {
    @KafkaListener(topics = "orders.placed")
    public void onOrder(String payload) { }
}
