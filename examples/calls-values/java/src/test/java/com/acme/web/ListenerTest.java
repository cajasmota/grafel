package com.acme.web;

import software.amazon.awssdk.services.sqs.SqsClient;

public class ListenerTest {
    void test(Listener instance, SqsClient sqs, String ack) {
        instance.receiveMessage("message", ack, "1");
    }
}
