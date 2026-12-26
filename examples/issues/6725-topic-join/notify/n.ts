import { Kafka } from 'kafkajs';
const kafka = new Kafka({ brokers: [] });
export async function emit() {
  await kafka.producer().send({ topic: 'orders.created', messages: [] });
}
