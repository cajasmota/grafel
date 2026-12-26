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
