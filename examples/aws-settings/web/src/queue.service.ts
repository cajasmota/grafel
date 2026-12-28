import { SQSClient, SendMessageCommand } from '@aws-sdk/client-sqs';

const sqs = new SQSClient({});

export async function enqueue(body: string) {
  return sqs.send(new SendMessageCommand({ QueueUrl: `${process.env.STAGE}-orders`, MessageBody: body }));
}
