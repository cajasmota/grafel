package com.example.lookalike;

public @interface KafkaListener {
    String[] topics() default {};
}
