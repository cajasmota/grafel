package com.acme;

import software.amazon.awssdk.services.sqs.SqsClient;

public class Handler {
    private final SqsClient sqs = SqsClient.create();

    public String handleRequest(String input) {
        deliver(new Send(System.getenv("JOBS_QUEUE"), input));
        forward(new Send(input, input));
        return input;
    }

    // s10: a component of a record made elsewhere.
    void deliver(Send send) {
        sqs.sendMessage(r -> r.queueUrl(send.queueUrl()).messageBody(send.body()));
    }

    // n6: no link, the record is made from request data.
    void forward(Send other) {
        sqs.sendMessage(r -> r.queueUrl(other.body()).messageBody("x"));
    }
}
