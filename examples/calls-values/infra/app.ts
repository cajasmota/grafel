import { App, Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';
import * as ddb from 'aws-cdk-lib/aws-dynamodb';
import * as kinesis from 'aws-cdk-lib/aws-kinesis';

const app = new App();
const stack = new Stack(app, 'Values');
const key = { name: 'id', type: ddb.AttributeType.STRING };
const fax = new ddb.Table(stack, 'Fax', { partitionKey: key });
const qa = new ddb.Table(stack, 'QAQueue', { partitionKey: key });
const closed = new ddb.Table(stack, 'ClosedMonths', { partitionKey: key });
const events = new kinesis.Stream(stack, 'events');
const periods = new ddb.Table(stack, 'Periods', { partitionKey: key });

new lambda.Function(stack, 'InputFn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/input-helper'), environment: { TABLE: periods.tableName } });
new lambda.Function(stack, 'FaxFn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/fax'), environment: { TABLE_NAME: fax.tableName } });
new lambda.Function(stack, 'QaFn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/qa'), environment: {} });
new lambda.Function(stack, 'Qa2Fn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/qa2'), environment: {} });
new lambda.Function(stack, 'Qa3Fn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/qa3'), environment: {} });
new lambda.Function(stack, 'ClosedFn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/closed'), environment: {} });
new lambda.Function(stack, 'DeleteFn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/delete'), environment: {} });
new lambda.Function(stack, 'StreamFn', { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset('../go/cmd/stream'), environment: { STREAM: events.streamName } });
new NodejsFunction(stack, 'JsFn', { entry: '../js/handler.mjs', handler: 'handler', environment: {} });
