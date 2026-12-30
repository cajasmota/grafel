package com.example.lookalike;

public class LookalikeListener {
    @RabbitListener(queues = "not.spring")
    public void onMessage(String payload) { }
}
