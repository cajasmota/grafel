import * as path from 'node:path';
import { Fn, Stack, StackProps } from 'aws-cdk-lib';
import { Code, Function as LambdaFn, Runtime } from 'aws-cdk-lib/aws-lambda';
import { SqsEventSource } from 'aws-cdk-lib/aws-lambda-event-sources';
import { ITopic, Topic } from 'aws-cdk-lib/aws-sns';
import { SqsSubscription } from 'aws-cdk-lib/aws-sns-subscriptions';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { StringParameter } from 'aws-cdk-lib/aws-ssm';
import { Construct } from 'constructs';
import { PAYMENTS_QUEUE_PARAM, PY_DIR } from './config';
import { GoService } from './constructs/go-service';
import { queueEnv, ShopTables, tableEnv } from './env';
import { allowOrderWork } from './grants';

export interface NotificationsStackProps extends StackProps {
  readonly tables: ShopTables;
  readonly orderEvents: ITopic;
}

export class NotificationsStack extends Stack {
  public readonly mailQueue: Queue;

  constructor(scope: Construct, id: string, props: NotificationsStackProps) {
    super(scope, id, props);
    const { tables, orderEvents } = props;

    this.mailQueue = new Queue(this, 'MailQueue');
    // case 23, case 32: a topic of OrdersStack delivers to a queue of this stack.
    orderEvents.addSubscription(new SqsSubscription(this.mailQueue));

    // case 31: the ARN of this topic is known only when deploying.
    const alerts = Topic.fromTopicArn(this, 'Alerts', Fn.importValue('platform-alerts-topic-arn'));

    // case 36: code folder plus handler string.
    const mailer = new LambdaFn(this, 'Mailer', {
      runtime: Runtime.PYTHON_3_12,
      // case 36
      handler: 'app.handler',
      // case 37
      code: Code.fromAsset(path.join(PY_DIR, 'mailer')),
      environment: {
        MAIL_LOG_TABLE: tables.audit.tableName,
        ALERTS_TOPIC_ARN: alerts.topicArn,
      },
    });
    // case 19
    mailer.addEventSource(new SqsEventSource(this.mailQueue));
    tables.audit.grantWriteData(mailer);
    alerts.grantPublish(mailer);

    // case 29: the ARN comes from a parameter store value.
    const paymentsArn = StringParameter.valueForStringParameter(this, PAYMENTS_QUEUE_PARAM);
    // case 28, case 29
    const payments = Queue.fromQueueArn(this, 'PaymentsQueue', paymentsArn);

    const settlement = new GoService(this, 'Settlement', {
      service: 'settlement',
      environment: { ...tableEnv(tables), ...queueEnv('MAIL', this.mailQueue) },
    }).fn;
    // case 19, case 29
    settlement.addEventSource(new SqsEventSource(payments));
    // case 17
    allowOrderWork(tables.orders, this.mailQueue, settlement);
  }
}
