import { ITable } from 'aws-cdk-lib/aws-dynamodb';
import { IGrantable } from 'aws-cdk-lib/aws-iam';
import { IQueue } from 'aws-cdk-lib/aws-sqs';

// case 17: grants made through a helper function.
export function allowOrderWork(table: ITable, outbox: IQueue, ...workers: IGrantable[]): void {
  for (const worker of workers) {
    // case 14
    table.grantReadWriteData(worker);
    // case 15
    outbox.grantSendMessages(worker);
  }
}
