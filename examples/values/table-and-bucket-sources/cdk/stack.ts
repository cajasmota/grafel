import { Stack, Duration } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as s3n from 'aws-cdk-lib/aws-s3-notifications';
import * as sources from 'aws-cdk-lib/aws-lambda-event-sources';
export class S extends Stack {
  constructor(scope: any, id: string) {
    super(scope, id);

    const t = new dynamodb.Table(this, 'T', { tableName: 'orders', partitionKey: { name: 'id', type: dynamodb.AttributeType.STRING }, stream: dynamodb.StreamViewType.NEW_IMAGE });
    const b = new s3.Bucket(this, 'B', { bucketName: 'uploads' });
    const a = new lambda.Function(this, 'OnChange', { runtime: lambda.Runtime.NODEJS_20_X, code: lambda.Code.fromAsset('fn'), handler: 'change.handler' });
    const o = new lambda.Function(this, 'OnObject', { runtime: lambda.Runtime.NODEJS_20_X, code: lambda.Code.fromAsset('fn'), handler: 'object.handler' });
    a.addEventSource(new sources.DynamoEventSource(t, { startingPosition: lambda.StartingPosition.LATEST }));
    b.addEventNotification(s3.EventType.OBJECT_CREATED, new s3n.LambdaDestination(o));
  }
}
