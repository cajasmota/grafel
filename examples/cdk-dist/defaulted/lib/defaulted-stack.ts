import * as path from 'node:path';
import { Stack } from 'aws-cdk-lib';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';

export class DefaultedStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    new NodejsFunction(this, 'DefaultedHandler', {
      entry: path.join(__dirname, '../out/orders/index.js'),
      handler: 'handle',
    });
  }
}
