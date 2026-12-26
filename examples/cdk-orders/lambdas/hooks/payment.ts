import { SendMessageCommand, SQSClient } from '@aws-sdk/client-sqs';

const sqs = new SQSClient({});

export async function handle(event: { body?: string }): Promise<{ statusCode: number; body: string }> {
  const { orderId } = JSON.parse(event.body ?? '{}');
  if (!orderId) {
    return { statusCode: 400, body: 'orderId is required' };
  }
  await sqs.send(new SendMessageCommand({
    QueueUrl: process.env.MAIL_QUEUE_URL,
    MessageBody: JSON.stringify({ orderId, track: `${process.env.CARRIER_URL}/${orderId}` }),
  }));
  return { statusCode: 202, body: 'queued' };
}
