import { App, Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import * as ddb from 'aws-cdk-lib/aws-dynamodb';

const app = new App();
const stack = new Stack(app, 'Shapes');
const key = { name: 'id', type: ddb.AttributeType.STRING };
const companies = new ddb.Table(stack, 'Companies', { partitionKey: key });
const invoices = new ddb.Table(stack, 'Invoices', { partitionKey: key });
const jobs = new sqs.Queue(stack, 'Jobs');
const go = (id: string, dir: string, environment: { [k: string]: string }) =>
  new lambda.Function(stack, id, { runtime: lambda.Runtime.PROVIDED_AL2023, handler: 'bootstrap', code: lambda.Code.fromAsset(dir), environment });
go('Company', '../go/app/cmd/company', { TABLE_NAME: companies.tableName });
go('Invoice', '../go/app/cmd/invoice', { TABLE_NAME: invoices.tableName });
go('Api', '../go/app/cmd/api', { JOBS_URL: jobs.queueUrl });
new lambda.Function(stack, 'PyJob', { runtime: lambda.Runtime.PYTHON_3_12, handler: 'job.handle', code: lambda.Code.fromAsset('../py'), environment: { TABLE_NAME: invoices.tableName, JOBS_URL: jobs.queueUrl } });
new lambda.Function(stack, 'JavaFn', { runtime: lambda.Runtime.JAVA_21, handler: 'com.acme.Handler::handleRequest', code: lambda.Code.fromAsset('../build'), environment: { JOBS_QUEUE: jobs.queueUrl } });
