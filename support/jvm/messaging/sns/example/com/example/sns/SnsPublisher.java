package com.example.sns;

import com.fasterxml.jackson.databind.ObjectMapper;
import software.amazon.awssdk.services.sns.SnsClient;
import software.amazon.awssdk.services.sns.model.PublishRequest;

public class SnsPublisher {
    private final SnsClient snsClient;
    private final ObjectMapper mapper = new ObjectMapper();
    private final SnsConfiguration configuration = new SnsConfiguration();

    public SnsPublisher(SnsClient snsClient) {
        this.snsClient = snsClient;
    }

    public void publish(OrderEvent event) {
        snsClient.publish(PublishRequest.builder()
            .topicArn("orders")
            .message(mapper.writeValueAsString(event))
            .build());
    }

    public void configured(OrderEvent event) {
        snsClient.publish(PublishRequest.builder().topicArn(configuration.getTopic()).message(mapper.writeValueAsString(event)).build());
    }

    public void local(OrderEvent event) {
        String body = mapper.writeValueAsString(event);
        snsClient.publish(PublishRequest.builder().topicArn("orders.local").message(body).build());
    }

    public void throughHelper(OrderEvent event) {
        send(mapper.writeValueAsString(event));
    }

    private void send(String body) {
        snsClient.publish(PublishRequest.builder().topicArn("orders.helper").message(body).build());
    }

    public void plain() {
        snsClient.publish(PublishRequest.builder().topicArn("orders.plain").message("hello").build());
    }

    public void unknown(String topic, String body) {
        snsClient.publish(PublishRequest.builder().topicArn(topic).message(body).build());
    }
}
