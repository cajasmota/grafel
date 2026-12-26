import * as path from 'node:path';
import { CfnParameter, Stack, StackProps } from 'aws-cdk-lib';
import { LambdaIntegration, RestApi } from 'aws-cdk-lib/aws-apigateway';
import { HttpApi, HttpMethod } from 'aws-cdk-lib/aws-apigatewayv2';
import { HttpLambdaIntegration } from 'aws-cdk-lib/aws-apigatewayv2-integrations';
import { IFunction, Runtime } from 'aws-cdk-lib/aws-lambda';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';
import { IQueue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { queueEnv } from './env';

export interface ApiStackProps extends StackProps {
  readonly checkout: IFunction;
  readonly getOrder: IFunction;
  readonly restock: IFunction;
  readonly mailQueue: IQueue;
}

export class ApiStack extends Stack {
  constructor(scope: Construct, id: string, props: ApiStackProps) {
    super(scope, id, props);
    const { checkout, getOrder, restock, mailQueue } = props;

    // case 24: REST API routes.
    const publicApi = new RestApi(this, 'PublicApi');
    const orders = publicApi.root.addResource('orders');
    orders.addMethod('POST', new LambdaIntegration(checkout));
    const oneOrder = orders.addResource('{orderId}');
    oneOrder.addMethod('GET', new LambdaIntegration(getOrder));

    // case 31: a value given at deploy time.
    const carrierUrl = new CfnParameter(this, 'CarrierUrl', { type: 'String' });

    // case 34: NodejsFunction with an entry.
    const paymentHook = new NodejsFunction(this, 'PaymentHook', {
      // case 34, case 37
      entry: path.join(__dirname, '../../lambdas/hooks/payment.ts'),
      handler: 'handle',
      runtime: Runtime.NODEJS_20_X,
      environment: {
        ...queueEnv('MAIL', mailQueue),
        CARRIER_URL: carrierUrl.valueAsString,
      },
    });
    // case 15, case 32
    mailQueue.grantSendMessages(paymentHook);

    // case 25: HTTP API routes.
    const hooks = new HttpApi(this, 'HooksApi');
    hooks.addRoutes({
      path: '/hooks/payment',
      methods: [HttpMethod.POST],
      integration: new HttpLambdaIntegration('PaymentHookIntegration', paymentHook),
    });
    hooks.addRoutes({
      path: '/stock/restock',
      methods: [HttpMethod.POST],
      integration: new HttpLambdaIntegration('RestockIntegration', restock),
    });
  }
}
