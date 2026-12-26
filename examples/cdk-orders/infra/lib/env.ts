import { ITable } from 'aws-cdk-lib/aws-dynamodb';
import { IQueue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { ENV } from './config';

export interface ShopTables {
  readonly orders: ITable;
  readonly stock: ITable;
  readonly audit: ITable;
}

export function baseEnv(scope: Construct): Record<string, string> {
  return { SHOP_STAGE: scope.node.tryGetContext('stage') ?? 'dev' };
}

// case 10: a helper builds the environment variables.
export function tableEnv(tables: ShopTables): Record<string, string> {
  // case 7: destructuring.
  const { orders, stock: stockLevels } = tables;
  return {
    [ENV.ordersTable]: orders.tableName,
    [ENV.stockTable]: stockLevels.tableName,
  };
}

// case 9: the variable name is a template string.
export function queueEnv(prefix: string, queue: IQueue): Record<string, string> {
  return { [`${prefix}_QUEUE_URL`]: queue.queueUrl };
}
