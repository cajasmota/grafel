import { SQSClient, SendMessageCommand } from '@aws-sdk/client-sqs';

const sqs = new SQSClient({});

export async function sendLegacy(): Promise<void> {
  await sqs.send(new SendMessageCommand({ QueueUrl: 'legacy-queue', MessageBody: 'x' }));
}
