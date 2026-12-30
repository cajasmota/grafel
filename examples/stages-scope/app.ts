import { App, Stack, Stage } from 'aws-cdk-lib';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

class Deploy extends Stage {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new sqs.Queue(new Stack(this, 'Service'), 'Orders');
  }
}
const app = new App();
for (const n of ['Dev', 'Prod']) new Deploy(app, n);

export function processOrder(): number {
  return 1;
}

export function flowStep(): number {
  return 2;
}
