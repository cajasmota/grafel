import { SQSClient, SendMessageCommand } from "@aws-sdk/client-sqs";

// No link: the queue URL comes from the environment, and no code of this repository sets it.
export async function enqueue(body) {
  await new SQSClient({}).send(new SendMessageCommand({ QueueUrl: process.env.QUEUE_URL, MessageBody: body }));
}
