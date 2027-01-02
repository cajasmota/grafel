import { SendMessageCommand, SQSClient } from "@aws-sdk/client-sqs";

const sqs = new SQSClient({});

export function indexedAddress() {
    const addresses = ["/indexed-http-first", "/indexed-http-second"];
    return fetch(addresses[0]);
}

export function indexedQueue() {
    const urls = [
        "https://sqs.us-east-1.amazonaws.com/123456789012/indexed-queue-first",
        "https://sqs.us-east-1.amazonaws.com/123456789012/indexed-queue-second",
    ];
    return sqs.send(new SendMessageCommand({ QueueUrl: urls[0], MessageBody: "test" }));
}
