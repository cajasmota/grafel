import { CfnOutput, Stack, StackProps } from 'aws-cdk-lib';
import { AttributeType, StreamViewType, Table } from 'aws-cdk-lib/aws-dynamodb';
import { EventBus } from 'aws-cdk-lib/aws-events';
import { Bucket } from 'aws-cdk-lib/aws-s3';
import { Topic } from 'aws-cdk-lib/aws-sns';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

export class ChannelsStack extends Stack {
  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);

    const parcels = new Table(this, 'Parcels', {
      tableName: 'parcels',
      partitionKey: { name: 'id', type: AttributeType.STRING },
      stream: StreamViewType.NEW_IMAGE,
    });
    const scans = new Bucket(this, 'Scans');
    const events = new Topic(this, 'ParcelEvents', { topicName: 'parcel-events' });
    const intake = new Queue(this, 'IntakeQueue', { queueName: 'parcel-intake' });
    const audit = new Queue(this, 'AuditQueue');
    const bus = new EventBus(this, 'Bus', { eventBusName: 'parcel-bus' });

    // case 2: shared between stacks by export name.
    new CfnOutput(this, 'IntakeArn', { value: intake.queueArn, exportName: 'hub-intake-arn' });
    new CfnOutput(this, 'EventsArn', { value: events.topicArn, exportName: 'hub-events-arn' });
    new CfnOutput(this, 'ParcelsName', { value: parcels.tableName, exportName: 'hub-parcels-name' });
    new CfnOutput(this, 'ScansName', { value: scans.bucketName, exportName: 'hub-scans-name' });
    new CfnOutput(this, 'AuditArn', { value: audit.queueArn, exportName: 'hub-audit-arn' });
    new CfnOutput(this, 'BusName', { value: bus.eventBusName, exportName: 'hub-bus-name' });
    new CfnOutput(this, 'StreamArn', { value: parcels.tableStreamArn!, exportName: 'hub-parcels-stream' });
  }
}
