import { Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';

export class OrderStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    new lambda.Function(this, 'OrderFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('..'),
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { SOME_VENDOR_LAMBDA_HANDLER: 'functions/order-handler.handler' },
    });
  }
}
