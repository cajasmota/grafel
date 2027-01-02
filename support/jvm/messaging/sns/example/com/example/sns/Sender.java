package com.example.sns;

import com.fasterxml.jackson.databind.ObjectMapper;
import software.amazon.awssdk.services.sns.SnsClient;
import software.amazon.awssdk.services.sns.model.PublishRequest;

public class Sender {
    private final SnsClient snsClient;
    private final ObjectMapper mapper = new ObjectMapper();

    public Sender(SnsClient snsClient) {
        this.snsClient = snsClient;
    }

    public <T> void send(Envelope<T> envelope) {
        snsClient.publish(PublishRequest.builder()
            .topicArn("orders.envelope")
            .message(mapper.writeValueAsString(envelope))
            .build());
    }

    public void sendPdf(Envelope<PdfMessage> m) {
        snsClient.publish(PublishRequest.builder()
            .topicArn("pdf.documents")
            .message(mapper.writeValueAsString(m))
            .build());
    }

    public void sendRaw(Envelope<?> envelope) {
        snsClient.publish(PublishRequest.builder()
            .topicArn("orders.raw")
            .message(mapper.writeValueAsString(envelope))
            .build());
    }
}
