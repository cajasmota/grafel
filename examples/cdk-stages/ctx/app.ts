import { App, Stack } from 'aws-cdk-lib';
import * as sqs from 'aws-cdk-lib/aws-sqs';
const app = new App();
// One app run several times: cdk deploy -c env=dev
const env = app.node.tryGetContext('env');
const stack = new Stack(app, 'Ctx');
new sqs.Queue(stack, 'Main');
if (env === 'dev') new sqs.Queue(stack, 'Debug');
