package com.acme;

import software.amazon.awssdk.services.sqs.SqsClient;
import software.amazon.awssdk.services.sqs.model.SendMessageRequest;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.enhanced.dynamodb.DynamoDbEnhancedClient;
import software.amazon.awssdk.enhanced.dynamodb.DynamoDbTable;

public class OrderHandler {
    private final SqsClient sqs = SqsClient.create();
    private final S3Client s3 = S3Client.create();
    private final DynamoDbEnhancedClient enhanced = DynamoDbEnhancedClient.create();
    private final Settings settings = new Settings();
    private final String queueUrl;

    public OrderHandler() {
        this.queueUrl = System.getenv("APP_QUEUE");
    }

    public String handleRequest(String input) {
        // case 22: a builder.
        sqs.sendMessage(SendMessageRequest.builder().queueUrl(System.getenv("APP_QUEUE")).messageBody(input).build());
        // case 23: a builder in a lambda, the name in a field.
        sqs.sendMessage(r -> r.queueUrl(this.queueUrl).messageBody(input));
        // case 24: the enhanced client.
        DynamoDbTable<Order> archive = enhanced.table("orders-archive", null);
        archive.putItem(new Order());
        // case 26: no link, the value is not followed.
        sqs.sendMessage(r -> r.queueUrl(settings.find(input)).messageBody(input));
        // case 27: no link, this function has no BUCKET.
        s3.getObject(r -> r.bucket(System.getenv("BUCKET")).key(input));
        return input;
    }
}
