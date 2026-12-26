import { GoFunction } from '@aws-cdk/aws-lambda-go-alpha';
import { Duration, StackProps } from 'aws-cdk-lib';
import { Table } from 'aws-cdk-lib/aws-dynamodb';
import { EventBus, Rule, Schedule } from 'aws-cdk-lib/aws-events';
import { LambdaFunction } from 'aws-cdk-lib/aws-events-targets';
import { PolicyStatement } from 'aws-cdk-lib/aws-iam';
import { SqsEventSource } from 'aws-cdk-lib/aws-lambda-event-sources';
import { IBucket } from 'aws-cdk-lib/aws-s3';
import { Topic } from 'aws-cdk-lib/aws-sns';
import { SqsSubscription } from 'aws-cdk-lib/aws-sns-subscriptions';
import { Queue, IQueue } from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { APP, CONSUMERS, CUSTOMER_INDEX, GO_DEFAULTS, LEGACY_CATALOG_NAME, PARTNER_FEED_ARN, PROD } from './config';
import { GoService } from './constructs/go-service';
import { QueuedFunction } from './constructs/queued-function';
import { queueEnv, ShopTables, tableEnv } from './env';
import { Queue as BacklogQueue } from './legacy/queue';
import { ServiceStack } from './service-stack';

export interface OrdersStackProps extends StackProps {
  readonly stage: string;
  readonly tables: ShopTables;
  readonly reports: IBucket;
}

export class OrdersStack extends ServiceStack {
  public readonly orderEvents: Topic;
  public readonly bus: EventBus;
  public readonly checkout: GoFunction;
  public readonly getOrder: GoFunction;
  public readonly restock: GoFunction;

  constructor(scope: Construct, id: string, props: OrdersStackProps) {
    super(scope, id, props);
    const { stage, tables, reports } = props;

    // case 9: physical names are template strings; the construct ids stay fixed.
    this.orderEvents = new Topic(this, 'OrderEvents', { topicName: `${APP}-order-events-${stage}` });
    this.bus = new EventBus(this, 'ShopBus', { eventBusName: `${APP}-bus-${stage}` });

    // case 27: an existing table.
    const catalog = Table.fromTableName(this, 'LegacyCatalog', LEGACY_CATALOG_NAME);
    // case 28: an existing queue.
    const partnerFeed: IQueue = Queue.fromQueueArn(this, 'PartnerFeed', PARTNER_FEED_ARN);

    this.checkout = new GoService(this, 'Checkout', {
      service: 'checkout',
      environment: {
        ...tableEnv(tables),
        ...queueEnv('AUDIT', this.auditQueue),
        CATALOG_TABLE: catalog.tableName,
        ORDER_TOPIC_ARN: this.orderEvents.topicArn,
        EVENT_BUS_NAME: this.bus.eventBusName,
        // case 42: passed, but the code never reads either of these.
        LEGACY_BUCKET: reports.bucketName,
        LEGACY_MODE: 'off',
      },
    }).fn;
    tables.orders.grantWriteData(this.checkout);
    // case 16: a grant on one index only.
    this.checkout.addToRolePolicy(new PolicyStatement({
      actions: ['dynamodb:Query'],
      resources: [`${tables.orders.tableArn}/index/${CUSTOMER_INDEX}`],
    }));
    // case 13
    catalog.grantReadData(this.checkout);
    this.orderEvents.grantPublish(this.checkout);
    this.bus.grantPutEventsTo(this.checkout);
    // case 15
    this.auditQueue.grantSendMessages(this.checkout);

    // case 41: not a CDK queue, so neither line makes anything.
    const backlog = new BacklogQueue(this, 'Backlog');
    backlog.grantSendMessages(this.checkout);

    // case 33: a relative entry is resolved from the folder that holds cdk.json.
    this.getOrder = new GoFunction(this, 'GetOrder', {
      ...GO_DEFAULTS,
      entry: 'services/cmd/getorder',
      environment: tableEnv(tables),
    });
    // case 13
    tables.orders.grantReadData(this.getOrder);

    // case 11: one QueuedFunction for each entry of the list.
    const consumers = new Map<string, QueuedFunction>();
    for (const { id: consumerId, service, writesOrders } of CONSUMERS) {
      const consumer = new QueuedFunction(this, consumerId, { service, environment: tableEnv(tables) });
      tables.orders.grantReadData(consumer.handler);
      if (writesOrders) {
        tables.orders.grantWriteData(consumer.handler);
      }
      // case 23: the topic delivers to the queue.
      this.orderEvents.addSubscription(new SqsSubscription(consumer.queue));
      consumers.set(consumerId, consumer);
    }

    const fulfilment = consumers.get('Fulfilment')!;
    fulfilment.handler.addEnvironment('PARTNER_QUEUE_URL', partnerFeed.queueUrl);
    // case 28
    partnerFeed.grantSendMessages(fulfilment.handler);

    const invoicing = consumers.get('Invoicing')!;
    invoicing.handler.addEnvironment('INVOICE_BUCKET', reports.bucketName);
    // case 32
    reports.grantPut(invoicing.handler);

    this.addStockSync(tables, catalog.tableName, catalog.tableArn);
    this.restock = this.addRestock(tables);

    // case 30: exists only in prod.
    if (stage === PROD) {
      const replay = new GoService(this, 'Replay', {
        service: 'replay',
        environment: queueEnv('TARGET', fulfilment.queue),
      }).fn;
      replay.addEventSource(new SqsEventSource(fulfilment.deadLetters));
      fulfilment.queue.grantSendMessages(replay);
    }
  }

  private addStockSync(tables: ShopTables, catalogName: string, catalogArn: string): void {
    // case 39: this `worker` and the one in addRestock are different functions.
    const worker = new GoService(this, 'StockSync', {
      service: 'stocksync',
      environment: { ...tableEnv(tables), CATALOG_TABLE: catalogName },
    }).fn;
    // case 14
    tables.stock.grantReadWriteData(worker);
    // case 18: a statement written by hand.
    worker.addToRolePolicy(new PolicyStatement({
      actions: ['dynamodb:GetItem'],
      resources: [catalogArn],
    }));
    // case 21: a schedule.
    new Rule(this, 'StockSyncSchedule', {
      schedule: Schedule.rate(Duration.minutes(15)),
      targets: [new LambdaFunction(worker)],
    });
  }

  private addRestock(tables: ShopTables): GoFunction {
    // case 39
    const worker = new GoService(this, 'Restock', { service: 'restock', environment: tableEnv(tables) }).fn;
    // case 13, case 39: read only; the read-write grant above belongs to StockSync.
    tables.stock.grantReadData(worker);
    // case 40: a grant that is commented out.
    // tables.stock.grantWriteData(worker);
    return worker;
  }
}
