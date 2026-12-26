import * as path from 'node:path';
import { Duration } from 'aws-cdk-lib';
import { Architecture } from 'aws-cdk-lib/aws-lambda';

// case 8: constants used from other files.
export const APP = 'kettle';
export const PROD = 'prod';
export const CUSTOMER_INDEX = 'byCustomer';
export const ENV = {
  ordersTable: 'ORDERS_TABLE',
  stockTable: 'STOCK_TABLE',
} as const;
export const LEGACY_CATALOG_NAME = 'legacy-catalog';
export const PARTNER_FEED_ARN = 'arn:aws:sqs:eu-west-1:111111111111:partner-feed';
export const PAYMENTS_QUEUE_PARAM = '/kettle/payments/queue-arn';

// case 37: __dirname is infra/lib, so these point at the repository root.
export const SERVICES_DIR = path.join(__dirname, '..', '..', 'services');
export const PY_DIR = path.join(__dirname, '../../py');

// case 5: defaults for every Go function.
export const GO_DEFAULTS = {
  memorySize: 256,
  timeout: Duration.seconds(30),
  architecture: Architecture.ARM_64,
};

// case 11: the list the consumer loop walks.
export const CONSUMERS = [
  { id: 'Fulfilment', service: 'fulfilment', writesOrders: true },
  { id: 'Invoicing', service: 'invoicing', writesOrders: false },
];
