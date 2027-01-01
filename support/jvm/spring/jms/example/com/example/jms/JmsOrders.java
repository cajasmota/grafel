package com.example.jms;

import org.springframework.jms.annotation.JmsListener;
import org.springframework.jms.core.JmsTemplate;

public class JmsOrders {
    private final JmsTemplate jmsTemplate;

    public JmsOrders(JmsTemplate jmsTemplate) {
        this.jmsTemplate = jmsTemplate;
    }

    public void publish(OrderEvent event) {
        jmsTemplate.convertAndSend("orders", event);
    }

    @JmsListener(destination = "orders")
    public void on(OrderEvent event) {
    }
}
