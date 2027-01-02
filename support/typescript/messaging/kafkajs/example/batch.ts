import { Kafka } from "kafkajs";
import { auditTopic } from "./topics";

const producer = new Kafka({ brokers: ["localhost:9092"] }).producer();

export function batch(topic: string) {
    const messages = [{ value: "placed", topic: "payload-only" }];
    const topicMessages = [{ topic: "orders", messages }, { topic: auditTopic, messages }, { topic, messages }];
    return producer.sendBatch({ topicMessages });
}

export function singleBatch() {
    return producer.sendBatch({ topicMessages: [{ topic: "invoices", messages: [] }] });
}

export function spreadBatch(unknownMessages: { topic: string }[]) {
    const more = [{ topic: "spread-first" }];
    return producer.sendBatch({ topicMessages: [...more, ...unknownMessages, { topic: "spread-last" }] });
}

const forwardBatch = (m: { topic: string }[]) => producer.sendBatch({ topicMessages: m });

export function sendThroughHelper() {
    return forwardBatch([{ topic: "helper-first" }, { topic: "helper-last" }]);
}

export function indexedBatch() {
    const names = ["indexed-first", "indexed-second"];
    return producer.sendBatch({ topicMessages: [{ topic: names[0] }] });
}

export function dynamicIndex(i: number) {
    const names = ["dynamic-first", "dynamic-second"];
    return producer.sendBatch({ topicMessages: [{ topic: names[i] }] });
}

export async function transactional() {
    const transaction = await producer.transaction();
    await transaction.send({ topic: "txn-single", messages: [] });
    await transaction.sendBatch({ topicMessages: [{ topic: "txn-batch", messages: [] }] });
    await transaction.commit();
}

export function holeBatch() {
    const names = [, "hole-second", "hole-third",];
    return producer.sendBatch({ topicMessages: [{ topic: names[1] }] });
}

const forwardSpread = (m: { topic: string }[]) =>
    producer.sendBatch({ topicMessages: [...m, { topic: "forward-extra" }] });

export function sendThroughSpread() {
    return forwardSpread([{ topic: "forward-first" }, { topic: "forward-last" }]);
}

export function unknownSpreadIndex(x: string[]) {
    return producer.sendBatch({ topicMessages: [{ topic: [...x, "after-unknown-spread"][0] }] });
}
