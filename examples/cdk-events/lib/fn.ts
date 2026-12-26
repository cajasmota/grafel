import * as path from 'node:path';
import { NodejsFunction, NodejsFunctionProps } from 'aws-cdk-lib/aws-lambda-nodejs';
import { Construct } from 'constructs';

export function handlerFn(scope: Construct, id: string, handler: string, props: NodejsFunctionProps = {}): NodejsFunction {
  return new NodejsFunction(scope, id, {
    entry: path.join(__dirname, '../lambdas/handlers.ts'),
    handler,
    ...props,
  });
}
