package com.acme;

import software.amazon.awssdk.services.sqs.SqsClient;

public class ClaimsHandler {
    private final SqsClient sqs;
    private final ClaimsProperties claims;
    private final DefaultProperties defaults;

    public ClaimsHandler(SqsClient sqs, ClaimsProperties claims, DefaultProperties defaults) {
        this.sqs = sqs;
        this.claims = claims;
        this.defaults = defaults;
    }

    public void sendClaims() {
        sqs.sendMessage(r -> r.queueUrl(claims.getLockTableName()).messageBody("x"));
    }

    public void sendDefaults() {
        sqs.sendMessage(r -> r.queueUrl(defaults.getLockTableName()).messageBody("x"));
    }
}
