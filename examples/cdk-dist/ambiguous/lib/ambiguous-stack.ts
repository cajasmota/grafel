import * as path from 'node:path';
import { Stack } from 'aws-cdk-lib';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';

export class AmbiguousStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    new NodejsFunction(this, 'AmbiguousHandler', {
      entry: path.join(__dirname, '../dist/orders/index.js'),
      handler: 'handler',
    });
  }
}
