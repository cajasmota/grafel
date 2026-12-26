import { Stack, StackProps } from 'aws-cdk-lib';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

// case 4: every stack that extends this one gets its own audit queue.
export abstract class ServiceStack extends Stack {
  protected readonly auditQueue: Queue;

  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);
    this.auditQueue = new Queue(this, 'AuditQueue');
  }
}
