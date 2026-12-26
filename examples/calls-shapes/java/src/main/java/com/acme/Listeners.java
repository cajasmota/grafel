package com.acme;

import io.awspring.cloud.sqs.annotation.SqsListener;
import software.amazon.awssdk.services.sqs.SqsClient;

public class Listeners {
    private final SqsClient sqs;
    private final QueueConfiguration config;
    private final BillingProperties billing;

    public Listeners(SqsClient sqs, QueueConfiguration config, BillingProperties billing) {
        this.sqs = sqs;
        this.config = config;
        this.billing = billing;
    }

    // s2: SpEL naming a property of a configuration class.
    @SqsListener(value = "#{queueConfiguration.getQueue()}")
    void orders(String m) {
    }

    // n4: no link, SpEL that cannot be resolved.
    @SqsListener(value = "#{someoneElse.getThing()}")
    void other(String m) {
    }

    // n5: no link, a placeholder that stays in the name.
    @SqsListener(value = "#{queueConfiguration.getPartial()}")
    void partial(String m) {
    }

    // s8: setters of a class filled from application.yml.
    void bill() {
        sqs.sendMessage(r -> r.queueUrl(billing.getQueueUrl()).messageBody("x"));
    }

    // s9: a getter that Lombok makes.
    void report() {
        sqs.sendMessage(r -> r.queueUrl(config.getReport()).messageBody("x"));
    }
}
