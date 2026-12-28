import * as path from 'node:path';
import { Stack } from 'aws-cdk-lib';
import { Code, Function as LambdaFn, Runtime } from 'aws-cdk-lib/aws-lambda';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';

export class OrdersStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    new NodejsFunction(this, 'OrdersApiHandler', {
      entry: path.join(__dirname, '../dist/lambda/orders/index.js'),
      handler: 'handler',
    });
    new LambdaFn(this, 'OrdersAsset', {
      runtime: Runtime.NODEJS_20_X,
      code: Code.fromAsset('dist/orders'),
      handler: 'index.handleOrder',
    });
  }
}
