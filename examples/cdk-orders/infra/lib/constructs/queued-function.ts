import { GoFunction } from '@aws-cdk/aws-lambda-go-alpha';
import { SqsEventSource } from 'aws-cdk-lib/aws-lambda-event-sources';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { GoService } from './go-service';

export interface QueuedFunctionProps {
  readonly service: string;
  readonly environment?: Record<string, string>;
  readonly maxReceiveCount?: number;
}

// case 1: a function with a queue and a dead letter queue, used in several places.
export class QueuedFunction extends Construct {
  public readonly queue: Queue;
  public readonly deadLetters: Queue;
  public readonly handler: GoFunction;

  constructor(scope: Construct, id: string, props: QueuedFunctionProps) {
    super(scope, id);
    // case 5: a default for a property the caller may leave out.
    const { service, environment, maxReceiveCount = 3 } = props;
    this.deadLetters = new Queue(this, 'DeadLetters');
    this.queue = new Queue(this, 'Queue', {
      deadLetterQueue: { queue: this.deadLetters, maxReceiveCount },
    });
    // case 2: one construct of this project uses another.
    this.handler = new GoService(this, 'Handler', { service, environment }).fn;
    // case 19
    this.handler.addEventSource(new SqsEventSource(this.queue, { batchSize: 5 }));
  }
}
