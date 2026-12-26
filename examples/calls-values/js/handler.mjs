import AWS from 'aws-sdk';
import { DynamoDBClient, GetItemCommand, BatchWriteCommand } from '@aws-sdk/client-dynamodb';

const ddb = new DynamoDBClient({});
const docClient = new AWS.DynamoDB.DocumentClient();
const TABLE = process.env.TABLE || 'metrics-cache';
const FILLED = 'FilledTable';

export const handler = async () => {
  await ddb.send(new GetItemCommand({ TableName: TABLE, Key: { id: { S: '1' } } }));
  const params = { TableName: 'Toggles' };
  docClient.query(params, (err, data) => {});
  await ddb.send(new BatchWriteCommand({ RequestItems: { [TABLE]: [] } }));
  const requestItems = {};
  requestItems[FILLED] = [];
  await ddb.send(new BatchWriteCommand({ RequestItems: requestItems }));
};
const BATCH_FILLED = 'BatchFilled';
export const extraItems = async () => {
  const items = {};
  items[BATCH_FILLED] = [];
  await ddb.send(new BatchWriteCommand({ RequestItems: items }));
};
const LATE = 'LateJs';
export const lateItems = async () => {
  const items = {};
  await ddb.send(new BatchWriteCommand({ RequestItems: items }));
  items[LATE] = [];
};
const LOOP_FILLED = 'LoopJs';
export const loopItems = async (rows) => {
  const items = {};
  for (const row of rows) {
    await ddb.send(new BatchWriteCommand({ RequestItems: items }));
    items[LOOP_FILLED] = [];
  }
};
