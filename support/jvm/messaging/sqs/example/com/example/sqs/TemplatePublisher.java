package com.example.sqs;

import io.awspring.cloud.sqs.operations.SqsTemplate;

public class TemplatePublisher {
    private SqsTemplate template;

    public void publish(OrderEvent event) {
        template.send("orders.template", event);
    }
}
