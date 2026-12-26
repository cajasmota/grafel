package com.example.events;

import org.springframework.context.ApplicationContext;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.security.access.prepost.PreAuthorize;

public class OrderPublisher {
    private final ApplicationEventPublisher publisher;
    private final ApplicationContext context;

    public OrderPublisher(ApplicationEventPublisher publisher, ApplicationContext context) {
        this.publisher = publisher;
        this.context = context;
    }

    @PreAuthorize("hasRole('ADMIN')")
    public void place(String id) {
        publisher.publishEvent(new OrderPlaced(id));
        context.publishEvent(new OrderPlaced(id));
    }

    public void nothing() {
        publisher.publishEvent(null);
    }
}
