package com.example.lookalike;

public class LookalikeListener {
    @KafkaListener(topics = "not.spring")
    public void onMessage(String payload) { }
}
