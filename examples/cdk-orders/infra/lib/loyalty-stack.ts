import { GoFunction } from '@aws-cdk/aws-lambda-go-alpha';
import { Stack, StackProps } from 'aws-cdk-lib';
import { AttributeType, Table } from 'aws-cdk-lib/aws-dynamodb';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

// case 38: bin/shop.ts never creates this stack.
export class LoyaltyStack extends Stack {
  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);
    const points = new Table(this, 'PointsTable', {
      partitionKey: { name: 'customerId', type: AttributeType.STRING },
    });
    const queue = new Queue(this, 'PointsQueue');
    const worker = new GoFunction(this, 'Points', {
      entry: 'services/cmd/report',
      environment: { ORDERS_TABLE: points.tableName },
    });
    points.grantReadWriteData(worker);
    queue.grantSendMessages(worker);
  }
}
