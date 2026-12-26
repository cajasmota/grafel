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

    const topic = new sns.Topic(this, 'Orders', { topicName: 'orders' });
    new lambda.Function(this, 'Pub', { runtime: lambda.Runtime.NODEJS_20_X, code: lambda.Code.fromAsset('fn'), handler: 'pub.handler',
      environment: { TOPIC_ARN: topic.topicArn } });
  }
}
