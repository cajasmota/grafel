import { App } from 'aws-cdk-lib';
import { ApiStack } from '../lib/api-stack';
import { DataStack } from '../lib/data-stack';
import { NotificationsStack } from '../lib/notifications-stack';
import { OrdersStack } from '../lib/orders-stack';
import { ReportsStack } from '../lib/reports-stack';

const app = new App();
// case 30: the stage comes from context, so it is only fixed at deploy time.
const stage: string = app.node.tryGetContext('stage') ?? 'dev';
const env = { account: '111111111111', region: 'eu-west-1' };

const data = new DataStack(app, 'DataStack', { env });
// case 3: tables made in DataStack reach the other stacks through props.
const orders = new OrdersStack(app, 'OrdersStack', { env, stage, tables: data.tables, reports: data.reports });
const notifications = new NotificationsStack(app, 'NotificationsStack', {
  env,
  tables: data.tables,
  orderEvents: orders.orderEvents,
});
new ReportsStack(app, 'ReportsStack', {
  env,
  stage,
  tables: data.tables,
  reports: data.reports,
  bus: orders.bus,
});
// case 32: functions and queues of two stacks are used by a third.
new ApiStack(app, 'ApiStack', {
  env,
  checkout: orders.checkout,
  getOrder: orders.getOrder,
  restock: orders.restock,
  mailQueue: notifications.mailQueue,
});
