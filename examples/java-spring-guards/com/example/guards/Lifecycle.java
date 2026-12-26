package com.example.guards;

import javax.annotation.PostConstruct;
import javax.annotation.PreDestroy;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class Lifecycle {
    @Bean
    public OrderService orderService() {
        return new OrderService();
    }

    @Bean("named")
    public OrderService namedOrderService() {
        return new OrderService();
    }

    @PostConstruct
    public void open() {
    }

    @PreDestroy
    public void close() {
    }
}
