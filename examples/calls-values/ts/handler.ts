import { SQSClient, ReceiveMessageCommand } from "@aws-sdk/client-sqs";
import { DynamoDBClient, BatchWriteCommand } from "@aws-sdk/client-dynamodb";

const client = new SQSClient({});
const queueUrl = process.env.QUEUE_URL ?? "orders-queue";
const ddb = new DynamoDBClient({});
const TS_TABLE = "TsFilledTable";

export async function poll() {
  await client.send(new ReceiveMessageCommand({ QueueUrl: queueUrl }));
}

export async function writeItems() {
  const items = {};
  items[TS_TABLE] = [];
  await ddb.send(new BatchWriteCommand({ RequestItems: items }));
}
