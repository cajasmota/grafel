import { Stack } from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as ddb from 'aws-cdk-lib/aws-dynamodb';
import { Construct } from 'constructs';

export class Shop extends Stack {
  constructor(scope: Construct, id: string, props: { stage: string; memory: number }) {
    super(scope, id, props);
    const table = props.stage === 'dev'
      ? new ddb.Table(this, 'DevOrders', { partitionKey: { name: 'id', type: ddb.AttributeType.STRING } })
      : new ddb.Table(this, 'Orders', { partitionKey: { name: 'id', type: ddb.AttributeType.STRING } });
    const api = new lambda.Function(this, 'Api', { code: lambda.Code.fromInline(''), handler: 'i.h', runtime: lambda.Runtime.NODEJS_20_X, memorySize: props.memory, environment: { TABLE: table.tableName } });
    table.grantReadData(api);
    if (props.stage === 'dev') {
      new lambda.Function(this, 'Seeder', { code: lambda.Code.fromInline(''), handler: 'i.h', runtime: lambda.Runtime.NODEJS_20_X });
    }
    // Missing in staging because of a condition.
    if (props.stage !== 'staging') {
      new lambda.Function(this, 'Audit', { code: lambda.Code.fromInline(''), handler: 'i.h', runtime: lambda.Runtime.NODEJS_20_X });
    }
    // Cannot be decided from the code.
    if (this.node.tryGetContext('withFlag')) {
      new lambda.Function(this, 'Flag', { code: lambda.Code.fromInline(''), handler: 'i.h', runtime: lambda.Runtime.NODEJS_20_X });
    }
  }
}
