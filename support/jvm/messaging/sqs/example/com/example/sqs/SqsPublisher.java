package com.example.sqs;

import com.fasterxml.jackson.databind.ObjectMapper;
import software.amazon.awssdk.services.sqs.SqsClient;
import software.amazon.awssdk.services.sqs.model.SendMessageRequest;

public class SqsPublisher {
    private final SqsClient sqsClient;
    private final ObjectMapper mapper = new ObjectMapper();

    public SqsPublisher(SqsClient sqsClient) {
        this.sqsClient = sqsClient;
    }

    public void publish(OrderEvent event) {
        sqsClient.sendMessage(SendMessageRequest.builder()
            .queueUrl("orders")
            .messageBody(mapper.writeValueAsString(event))
            .build());
    }

    public void lambda(OrderEvent event) {
        sqsClient.sendMessage(r -> r.queueUrl("orders.lambda").messageBody(mapper.writeValueAsString(event)));
    }
}
