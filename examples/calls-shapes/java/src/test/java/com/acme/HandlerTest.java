package com.acme;

import com.acme.Names;

import software.amazon.awssdk.services.sqs.SqsClient;

public class HandlerTest {
    // s15: test code is marked.
    void seeds(SqsClient sqs) {
        sqs.sendMessage(r -> r.queueUrl("test-queue").messageBody("x"));
        // s16: test code may read a value of production code.
        sqs.sendMessage(r -> r.queueUrl(Names.AUDIT).messageBody("x"));
    }
}
