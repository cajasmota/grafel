package com.example.lookalike;

public @interface RabbitListener {
    String[] queues() default {};
}
