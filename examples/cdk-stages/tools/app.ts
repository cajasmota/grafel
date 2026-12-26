import { App, Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

class Service extends Stack {
  constructor(scope: Construct, id: string, props: { name: string }) {
    super(scope, id);
    new lambda.Function(this, 'Fn', { code: lambda.Code.fromInline(''), handler: 'i.h', runtime: lambda.Runtime.NODEJS_20_X });
  }
}
const app = new App();
// Two services of one class made in a loop: two things, not two stages.
for (const name of ['billing', 'shipping']) new Service(app, name, { name });
// Names built from parts: one known, one not.
const extra = new Stack(app, 'extra');
const known = 'dev';
new sqs.Queue(extra, known.charAt(0).toUpperCase() + known.substring(1) + '-Known');
const who: string = app.node.tryGetContext('who');
new sqs.Queue(extra, who.charAt(0).toUpperCase() + who.substring(1) + '-Q');
