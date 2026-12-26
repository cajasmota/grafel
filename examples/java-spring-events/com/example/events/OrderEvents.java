package com.example.events;

import org.springframework.context.event.EventListener;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.transaction.event.TransactionalEventListener;

public class OrderEvents {
    @Scheduled(cron = "0 0 2 * * *")
    public void nightly() {
    }

    @Scheduled(fixedRate = 5000)
    public void poll() {
    }

    @Scheduled(fixedDelayString = "${orders.delay:1500}")
    public void retry() {
    }

    @EventListener
    public void onOrder(OrderPlaced event) {
    }

    @TransactionalEventListener(classes = OrderPlaced.class)
    public void afterOrder(Object event) {
    }
}
