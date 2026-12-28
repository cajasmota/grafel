import * as path from 'node:path';
import { Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';
import * as sqs from 'aws-cdk-lib/aws-sqs';

export class FnStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    const javaQueue = new sqs.Queue(this, 'JavaQueue');
    const wholeQueue = new sqs.Queue(this, 'WholeQueue');
    new lambda.Function(this, 'JavaFn', {
      runtime: lambda.Runtime.JAVA_21,
      handler: 'Handler::handleRequest',
      code: lambda.Code.fromAsset('a'),
      environment: { JAVA_QUEUE: javaQueue.queueUrl },
    });
    new NodejsFunction(this, 'WholeFn', {
      entry: path.join(__dirname, '../lambdas/whole.ts'),
      handler: 'handler',
      environment: { WHOLE_QUEUE: wholeQueue.queueUrl },
    });
  }
}
