import * as path from 'node:path';
import { Stack } from 'aws-cdk-lib';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';

export class MissingStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    new NodejsFunction(this, 'MissingHandler', {
      entry: path.join(__dirname, '../dist/lib/target.js'),
      handler: 'handler',
    });
  }
}
