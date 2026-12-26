package com.acme;

import io.awspring.cloud.sqs.annotation.SqsListener;
import io.awspring.cloud.sns.core.SnsTemplate;
import org.springframework.stereotype.Component;

@Component
public class Listener {
    private final SnsTemplate sns;

    public Listener(SnsTemplate sns) {
        this.sns = sns;
    }

    // case 21: the queue comes from application.yml.
    @SqsListener("${app.queue}")
    void on(String message) {
        // case 25: a topic by its ARN.
        sns.sendNotification("arn:aws:sns:eu-west-1:111111111111:alerts", message, "s");
    }
}
