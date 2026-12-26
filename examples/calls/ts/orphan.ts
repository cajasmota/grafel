import { SQSClient, SendMessageCommand } from '@aws-sdk/client-sqs';

// case 14: no link, no function of the CDK code runs this.
export async function orphan() {
  await new SQSClient({}).send(new SendMessageCommand({ QueueUrl: process.env.QUEUE_URL, MessageBody: 'x' }));
}
