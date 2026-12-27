import { Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as nodejs from 'aws-cdk-lib/aws-lambda-nodejs';

export class OrderStack extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);
    new lambda.Function(this, 'OrderFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('..'),
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { SOME_VENDOR_LAMBDA_HANDLER: 'functions/order-handler.handler' },
    });
    new lambda.Function(this, 'NoVarFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('..'),
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { OTHER: 'x' },
    });
    new lambda.Function(this, 'MissingFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('..'),
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { DD_LAMBDA_HANDLER: 'functions/no-such-handler.handler' },
    });
    new lambda.Function(this, 'TwoNamesFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('..'),
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: {
        NEW_RELIC_LAMBDA_HANDLER: 'functions/new-relic-handler.newRelicHandler',
        DD_LAMBDA_HANDLER: 'functions/dd-handler.ddHandler',
      },
    });
    new lambda.Function(this, 'NormalFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('functions'),
      handler: 'order-handler.handler',
      environment: { DD_LAMBDA_HANDLER: 'functions/dd-handler.ddHandler' },
    });
    new lambda.Function(this, 'RootFn', {
      runtime: lambda.Runtime.NODEJS_20_X,
      code: lambda.Code.fromAsset('functions'),
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { DD_LAMBDA_HANDLER: 'root-handler.rootHandler' },
    });
    new nodejs.NodejsFunction(this, 'NodeRootFn', {
      entry: 'functions/order-handler.ts',
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { DD_LAMBDA_HANDLER: 'root-handler.rootHandler' },
    });
    new nodejs.NodejsFunction(this, 'NodeWrapFn', {
      entry: 'functions/order-handler.ts',
      handler: 'node_modules/some-wrapper/handler.handler',
      environment: { DD_LAMBDA_HANDLER: 'dd-handler.ddHandler' },
    });
  }
}
