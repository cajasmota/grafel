import * as path from 'node:path';
import { Aws, StackProps } from 'aws-cdk-lib';
import { EventBus, IEventBus, Rule, Schedule } from 'aws-cdk-lib/aws-events';
import { LambdaFunction, SqsQueue } from 'aws-cdk-lib/aws-events-targets';
import { PolicyStatement } from 'aws-cdk-lib/aws-iam';
import { Code, Function as LambdaFn, Runtime, StartingPosition } from 'aws-cdk-lib/aws-lambda';
import { DynamoEventSource } from 'aws-cdk-lib/aws-lambda-event-sources';
import { NodejsFunction } from 'aws-cdk-lib/aws-lambda-nodejs';
import { Bucket, EventType, IBucket } from 'aws-cdk-lib/aws-s3';
import { LambdaDestination, SqsDestination } from 'aws-cdk-lib/aws-s3-notifications';
import { Construct } from 'constructs';
import { APP, ENV, PROD, PY_DIR } from './config';
import { AuditedWorker } from './constructs/audited-worker';
import { GoService } from './constructs/go-service';
import { ShopTables } from './env';
import { ServiceStack } from './service-stack';

export interface ReportsStackProps extends StackProps {
  readonly stage: string;
  readonly tables: ShopTables;
  readonly reports: IBucket;
  readonly bus: IEventBus;
}

export class ReportsStack extends ServiceStack {
  constructor(scope: Construct, id: string, props: ReportsStackProps) {
    super(scope, id, props);
    const { tables, reports, bus, stage } = props;
    const { orders, stock, audit: auditTable } = tables;

    const uploads = new Bucket(this, 'Uploads');
    const thumbnails = new LambdaFn(this, 'Thumbnails', {
      runtime: Runtime.PYTHON_3_12,
      // case 36: the handler is in a sub folder.
      handler: 'handlers.resize.main',
      // case 37
      code: Code.fromAsset(path.join(PY_DIR, 'thumbs')),
      environment: { THUMB_BUCKET: uploads.bucketName },
    });
    uploads.grantReadWrite(thumbnails);
    // case 26: S3 notifications, to a function and to a queue.
    uploads.addEventNotification(EventType.OBJECT_CREATED, new LambdaDestination(thumbnails), { prefix: 'incoming/' });
    // case 4, case 26
    uploads.addEventNotification(EventType.OBJECT_REMOVED, new SqsDestination(this.auditQueue));

    // case 12: two report functions and two schedules from one list.
    ['daily', 'weekly'].map((period) => {
      const report = new GoService(this, `${period}Report`, {
        service: 'report',
        environment: {
          REPORT_PERIOD: period,
          [ENV.ordersTable]: orders.tableName,
          REPORTS_BUCKET: reports.bucketName,
        },
      }).fn;
      // case 13
      orders.grantReadData(report);
      reports.grantPut(report);
      // case 21
      new Rule(this, `${period}ReportSchedule`, {
        schedule: period === 'daily'
          ? Schedule.cron({ minute: '0', hour: '1' })
          : Schedule.cron({ minute: '0', hour: '2', weekDay: 'MON' }),
        targets: [new LambdaFunction(report)],
      });
      return report;
    });

    const projector = new GoService(this, 'Projector', {
      service: 'projector',
      environment: { [ENV.stockTable]: stock.tableName },
    }).fn;
    // case 20: the table stream of a table from DataStack.
    projector.addEventSource(new DynamoEventSource(orders, { startingPosition: StartingPosition.LATEST }));
    // case 14
    stock.grantReadWriteData(projector);

    const auditor = new AuditedWorker(this, 'Auditor', { service: 'auditor', auditTable });

    // case 22: a rule with a pattern, on the bus of OrdersStack.
    new Rule(this, 'OrderPlacedRule', {
      eventBus: bus,
      eventPattern: { source: [`${APP}.orders`], detailType: ['OrderPlaced'] },
      targets: [new LambdaFunction(projector), new SqsQueue(auditor.pipeline.queue)],
    });

    // case 35: no entry, so the code is in reports-stack.exporter.ts next to this file.
    const exporter = new NodejsFunction(this, 'exporter', {
      runtime: Runtime.NODEJS_20_X,
      environment: {
        REPORTS_BUCKET: reports.bucketName,
        // case 31: the region, and so the name, is known only when deploying.
        ARCHIVE_TABLE: `${APP}-archive-${Aws.REGION}`,
      },
    });
    reports.grantRead(exporter);
    // case 18, case 31: a wildcard over tables that this app does not declare.
    exporter.addToRolePolicy(new PolicyStatement({
      actions: ['dynamodb:Scan'],
      resources: [`arn:aws:dynamodb:*:${this.account}:table/${APP}-archive-*`],
    }));

    if (stage === PROD) {
      // case 30: a grant that exists only in prod.
      auditTable.grantReadData(exporter);
    }
  }

  // case 38: nothing calls this method, so none of it exists.
  protected addPreviewBus(table: ShopTables): void {
    const preview = new GoService(this, 'Preview', { service: 'report' }).fn;
    table.orders.grantReadData(preview);
    new EventBus(this, 'PreviewBus');
  }
}
