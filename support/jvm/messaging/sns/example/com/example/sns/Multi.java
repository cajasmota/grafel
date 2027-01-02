package com.example.sns;

import com.fasterxml.jackson.databind.ObjectMapper;
import software.amazon.awssdk.services.sns.SnsClient;
import software.amazon.awssdk.services.sns.model.PublishRequest;

public class Multi {
    private final ObjectMapper mapper = new ObjectMapper();
    private SnsClient snsClient;
    private Sender sender;

    public void sendBoth(Envelope<PdfMessage> m, OrderEvent event) {
        snsClient.publish(PublishRequest.builder().topicArn("pdf.own").message(mapper.writeValueAsString(m)).build());
        sender.send(new Envelope<OrderEvent>(event));
    }

    public void either(boolean pdf, PdfMessage m, OrderEvent event) {
        snsClient.publish(PublishRequest.builder().topicArn("either")
            .message(mapper.writeValueAsString(pdf ? new Envelope<PdfMessage>(m) : new Envelope<OrderEvent>(event))).build());
    }

    public void two(boolean pdf, PdfMessage m, OrderEvent event) {
        snsClient.publish(PublishRequest.builder().topicArn("two").message(mapper.writeValueAsString(pdf ? m : event)).build());
    }
}
