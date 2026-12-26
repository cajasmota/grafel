import { EventBridgeClient, PutEventsCommand } from '@aws-sdk/client-eventbridge';
import { SQSClient, SendMessageCommand } from '@aws-sdk/client-sqs';
import { SFNClient, StartExecutionCommand } from '@aws-sdk/client-sfn';
import * as AWS from 'aws-sdk';
import { SOURCE } from './names';
import { config } from './config';
import { Notifier } from './notifier';

const bridge = new EventBridgeClient({});
const sqs = new SQSClient({});
const sfn = new SFNClient({});
const docs = new AWS.DynamoDB.DocumentClient();

async function lookup(): Promise<string> {
  return (await fetch('http://config')).text();
}

export const handler = async (event: any) => {
  const notifier = new Notifier(process.env.TOPIC_ARN!);
  await notifier.notify('x');
  // case 10: source from another file, matched with the rule.
  await bridge.send(new PutEventsCommand({ Entries: [{ EventBusName: process.env.BUS, Source: SOURCE, DetailType: 'OrderPlaced', Detail: '{}' }] }));
  // case 11: DocumentClient of v2 through a configuration object.
  await docs.get({ TableName: config.table, Key: { id: '1' } }).promise();
  // case 12: no link, the address comes from a service.
  await sqs.send(new SendMessageCommand({ QueueUrl: await lookup(), MessageBody: 'x' }));
  // case 13: no link, one of two, picked while running.
  await sqs.send(new SendMessageCommand({ QueueUrl: event.fast ? 'fast-queue' : 'slow-queue', MessageBody: 'x' }));
  // case 28: a state machine.
  await sfn.send(new StartExecutionCommand({ stateMachineArn: process.env.MACHINE }));
};

export function countdown(n: number): number {
  if (n <= 0) return 0;
  return countdown(n - 1);
}
