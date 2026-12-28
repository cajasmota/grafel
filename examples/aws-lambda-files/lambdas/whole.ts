import { SendMessageCommand, SQSClient } from '@aws-sdk/client-sqs';

const sqs = new SQSClient({});

export class Worker {
  async handler(event: unknown) {
    return { ok: false };
  }
}

export async function handler(event: unknown) {
  await sqs.send(new SendMessageCommand({
    QueueUrl: process.env.WHOLE_QUEUE,
    MessageBody: 'x',
  }));
  return { ok: true };
}
