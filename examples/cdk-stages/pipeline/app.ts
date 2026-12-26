import { App, Stack, Stage } from 'aws-cdk-lib';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

class Work extends Stack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new sqs.Queue(this, 'Jobs');
  }
}
class Env extends Stage {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new Work(this, 'Work');
  }
}
const app = new App();
new Env(app, 'Dev');
new Env(app, 'Prod');
