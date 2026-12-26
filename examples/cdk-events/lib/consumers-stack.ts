import { Fn, Stack, StackProps } from 'aws-cdk-lib';
import { Table } from 'aws-cdk-lib/aws-dynamodb';
import { EventBus, Rule } from 'aws-cdk-lib/aws-events';
import { LambdaFunction } from 'aws-cdk-lib/aws-events-targets';
import { PolicyStatement } from 'aws-cdk-lib/aws-iam';
import { CfnEventSourceMapping, EventSourceMapping, FilterCriteria, FilterRule, StartingPosition } from 'aws-cdk-lib/aws-lambda';
import { DynamoEventSource, S3EventSource, SqsEventSource } from 'aws-cdk-lib/aws-lambda-event-sources';
import { Bucket, CfnBucket, EventType } from 'aws-cdk-lib/aws-s3';
import { LambdaDestination } from 'aws-cdk-lib/aws-s3-notifications';
import { CfnSubscription, Subscription, SubscriptionFilter, SubscriptionProtocol, Topic } from 'aws-cdk-lib/aws-sns';
import { SqsSubscription } from 'aws-cdk-lib/aws-sns-subscriptions';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { handlerFn } from './fn';

export class ConsumersStack extends Stack {
  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);

    // case 2: imports by export name.
    const intake = Queue.fromQueueArn(this, 'Intake', Fn.importValue('hub-intake-arn'));
    const events = Topic.fromTopicArn(this, 'Events', Fn.importValue('hub-events-arn'));
    const audit = Queue.fromQueueArn(this, 'Audit', Fn.importValue('hub-audit-arn'));
    const parcelsName = Fn.importValue('hub-parcels-name');

    // case 3: event source mappings in all their forms.
    const intakeFn = handlerFn(this, 'IntakeFn', 'intake', {
      environment: { PARCELS_TABLE: parcelsName },
      events: [new SqsEventSource(intake, { filters: [FilterCriteria.filter({ kind: FilterRule.isEqual('parcel') })] })],
    });
    const auditFn = handlerFn(this, 'AuditFn', 'audit');
    new EventSourceMapping(this, 'AuditMapping', { target: auditFn, eventSourceArn: audit.queueArn });
    const extra = new Queue(this, 'Extra');
    auditFn.addEventSourceMapping('ExtraMapping', { eventSourceArn: extra.queueArn });
    const raw = new Queue(this, 'Raw');
    new CfnEventSourceMapping(this, 'RawMapping', { functionName: auditFn.functionName, eventSourceArn: raw.queueArn });

    // case 4: topic to queue, in all forms.
    events.addSubscription(new SqsSubscription(extra, { filterPolicy: { weight: SubscriptionFilter.numericFilter({ greaterThan: 10 }) } }));
    new Subscription(this, 'RawSub', { topic: events, protocol: SubscriptionProtocol.SQS, endpoint: raw.queueArn });
    const l1Queue = new Queue(this, 'L1Queue');
    new CfnSubscription(this, 'L1Sub', { topicArn: events.topicArn, protocol: 'sqs', endpoint: l1Queue.queueArn });

    // case 5: table streams and bucket notifications.
    const rows = handlerFn(this, 'RowFn', 'rowChange');
    const parcels = Table.fromTableAttributes(this, 'ParcelsRef', { tableStreamArn: Fn.importValue('hub-parcels-stream'), tableName: parcelsName });
    rows.addEventSource(new DynamoEventSource(parcels, { startingPosition: StartingPosition.TRIM_HORIZON }));
    const inbox = new Bucket(this, 'Inbox');
    const drop = handlerFn(this, 'DropFn', 'fileDrop');
    inbox.addEventNotification(EventType.OBJECT_CREATED, new LambdaDestination(drop));
    const archive = new Bucket(this, 'Archive');
    drop.addEventSource(new S3EventSource(archive, { events: [EventType.OBJECT_REMOVED] }));
    new CfnBucket(this, 'Dumps', {
      notificationConfiguration: { queueConfigurations: [{ event: 's3:ObjectCreated:*', queue: extra.queueArn }] },
    });

    // case 6: a bus, a rule with its pattern, a target.
    const bus = EventBus.fromEventBusName(this, 'HubBus', Fn.importValue('hub-bus-name'));
    const notifyFn = handlerFn(this, 'NotifyFn', 'notify');
    new Rule(this, 'Delivered', {
      eventBus: bus,
      eventPattern: { source: ['parcel.tracking'], detailType: ['Delivered'] },
      targets: [new LambdaFunction(notifyFn)],
    });

    // case 7: a policy that names a queue by its ARN written as text, and one that names nothing.
    notifyFn.addToRolePolicy(new PolicyStatement({
      actions: ['sqs:SendMessage'],
      resources: [`arn:aws:sqs:${this.region}:${this.account}:parcel-intake`],
    }));
    notifyFn.addToRolePolicy(new PolicyStatement({
      actions: ['sns:Publish'],
      resources: [`arn:aws:sns:${this.region}:${this.account}:parcel-*`],
    }));

    // case 8: monitoring wrappers are the handler, the real one is in a variable.
    handlerFn(this, 'TracedFn', '/opt/nodejs/node_modules/datadog-lambda-js/handler.handler', {
      environment: { DD_LAMBDA_HANDLER: 'handlers.traced' },
    });
    handlerFn(this, 'RelicFn', 'newrelic-lambda-wrapper.handler').addEnvironment('NEW_RELIC_LAMBDA_HANDLER', 'handlers.charge');
  }
}
