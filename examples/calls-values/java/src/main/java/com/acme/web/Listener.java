package com.acme.web;

import io.awspring.cloud.sqs.annotation.SqsListener;

public class Listener {
    @SqsListener(value = "#{queueConfiguration.getQueue()}", acknowledgementMode = "MANUAL")
    public void receiveMessage(String message, String ack, String id) {
    }

    @SqsListener(queueNames = "${probe.queue-name}", acknowledgementMode = "MANUAL")
    public void fromUnset(String message) {
    }

    @SqsListener(queueNames = "second-queue", acknowledgementMode = "MANUAL")
    public void fromLiteral(String message) {
    }
}
