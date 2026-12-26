package com.acme.web;

import com.acme.Names;

import software.amazon.awssdk.services.sqs.SqsClient;

public class AuditHandler {
    private final SqsClient sqs;

    public AuditHandler(SqsClient sqs) {
        this.sqs = sqs;
    }

    public void send() {
        sqs.sendMessage(r -> r.queueUrl(Names.AUDIT).messageBody("x"));
    }

    public void sendQualified() {
        sqs.sendMessage(r -> r.queueUrl(com.acme.Names.AUDIT).messageBody("x"));
    }
}
