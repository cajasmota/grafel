package com.example.sqs;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.awspring.cloud.sqs.annotation.SqsListener;

public class SqsListenerClass {
    private final ObjectMapper mapper = new ObjectMapper();

    @SqsListener("orders")
    public void on(OrderEvent event) {
    }

    @SqsListener(queueNames = "orders.json")
    public void onBody(String body) throws Exception {
        OrderEvent event = mapper.readValue(body, OrderEvent.class);
    }

    @SqsListener("orders.plain")
    public void onPlain(String body) {
    }

    // The field decides what the message is: no type is known, so no link.
    @SqsListener("orders.tree")
    public void onTree(String message) throws Exception {
        JsonNode node = mapper.readTree(message);
        if (node.get("kind").asText().equals("order")) {
            return;
        }
    }

    @SqsListener("orders.typed")
    public void onTyped(String message) throws Exception {
        JsonNode node = mapper.readTree(message);
        OrderEvent event = mapper.treeToValue(node, OrderEvent.class);
    }
}
