import { App, Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as ddb from 'aws-cdk-lib/aws-dynamodb';
import * as events from 'aws-cdk-lib/aws-events';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as kinesis from 'aws-cdk-lib/aws-kinesis';
import * as sfn from 'aws-cdk-lib/aws-stepfunctions';

const app = new App();
const stack = new Stack(app, 'Shop');
const orders = new sqs.Queue(stack, 'Orders');
const audit = new sqs.Queue(stack, 'Audit');
new sqs.Queue(stack, 'Legacy', { queueName: 'legacy-queue' });
const topic = new sns.Topic(stack, 'Events');
const table = new ddb.Table(stack, 'Table', { partitionKey: { name: 'id', type: ddb.AttributeType.STRING } });
const bus = new events.EventBus(stack, 'Bus');
const files = new s3.Bucket(stack, 'Files');
const clicks = new kinesis.Stream(stack, 'Clicks');
const flow = new sfn.StateMachine(stack, 'Flow', { definition: new sfn.Pass(stack, 'P') });
new events.Rule(stack, 'Placed', { eventBus: bus, eventPattern: { source: ['shop.orders'], detailType: ['OrderPlaced'] } });

new lambda.Function(stack, 'GoA', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/a'), environment: { QUEUE_URL: orders.queueUrl, TABLE: table.tableName } });
new lambda.Function(stack, 'GoB', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/b'), environment: { QUEUE_URL: audit.queueUrl } });
new NodejsFunction(stack, 'TsSend', { entry: '../ts/send.ts', handler: 'handler', environment: { TOPIC_ARN: topic.topicArn, BUS: bus.eventBusName, TABLE: table.tableName, MACHINE: flow.stateMachineArn } });
new lambda.Function(stack, 'PyWrite', { runtime: lambda.Runtime.PYTHON_3_12, handler: 'handler.main', code: lambda.Code.fromAsset('../py'), environment: { TABLE: table.tableName, BUCKET: files.bucketName, STREAM: clicks.streamName } });
new lambda.Function(stack, 'JavaFn', { runtime: lambda.Runtime.JAVA_21, handler: 'com.acme.OrderHandler::handleRequest', code: lambda.Code.fromAsset('../java/target/app.jar'), environment: { APP_QUEUE: orders.queueUrl } });
