package com.example.sns;

import com.fasterxml.jackson.databind.ObjectMapper;
import software.amazon.awssdk.services.sns.SnsClient;
import software.amazon.awssdk.services.sns.model.PublishRequest;

// The request is built in steps, in variables of its own.
public class StepPublisher {
    private final ObjectMapper mapper = new ObjectMapper();
    private SnsClient client;

    public void publish(OrderEvent event) throws Exception {
        String payload = mapper.writeValueAsString(event);
        PublishRequest request = PublishRequest.builder().topicArn("orders.steps").message(payload).build();
        client.publish(request);
    }

    // Text is sent; the event only goes into the log.
    public void ping(OrderEvent event) throws Exception {
        System.out.println(mapper.writeValueAsString(event));
        PublishRequest request = PublishRequest.builder().topicArn("orders.ping").message("ping").build();
        client.publish(request);
    }
}
