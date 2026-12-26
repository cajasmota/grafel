import { RemovalPolicy, Stack, StackProps } from 'aws-cdk-lib';
import { AttributeType, StreamViewType, Table, TableEncryption } from 'aws-cdk-lib/aws-dynamodb';
import { Key } from 'aws-cdk-lib/aws-kms';
import { Bucket } from 'aws-cdk-lib/aws-s3';
import { Construct } from 'constructs';
import { CUSTOMER_INDEX } from './config';
import { ShopTables } from './env';

export class DataStack extends Stack {
  public readonly tables: ShopTables;
  public readonly reports: Bucket;

  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);

    const dataKey = new Key(this, 'DataKey', { enableKeyRotation: true });

    // case 3
    const orders = new Table(this, 'OrdersTable', {
      partitionKey: { name: 'orderId', type: AttributeType.STRING },
      stream: StreamViewType.NEW_AND_OLD_IMAGES,
      encryption: TableEncryption.CUSTOMER_MANAGED,
      encryptionKey: dataKey,
      removalPolicy: RemovalPolicy.RETAIN,
    });
    orders.addGlobalSecondaryIndex({
      indexName: CUSTOMER_INDEX,
      partitionKey: { name: 'customerId', type: AttributeType.STRING },
    });
    const stock = new Table(this, 'StockTable', {
      partitionKey: { name: 'sku', type: AttributeType.STRING },
    });
    const audit = new Table(this, 'AuditTable', {
      partitionKey: { name: 'eventId', type: AttributeType.STRING },
    });
    this.tables = { orders, stock, audit };
    this.reports = new Bucket(this, 'Reports');
  }
}
