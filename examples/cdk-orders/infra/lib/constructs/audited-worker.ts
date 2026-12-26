import { ITable } from 'aws-cdk-lib/aws-dynamodb';
import { Construct } from 'constructs';
import { QueuedFunction, QueuedFunctionProps } from './queued-function';

export interface AuditedWorkerProps extends QueuedFunctionProps {
  readonly auditTable: ITable;
}

// case 2: built on QueuedFunction, which is built on GoService.
export class AuditedWorker extends Construct {
  public readonly pipeline: QueuedFunction;

  constructor(scope: Construct, id: string, props: AuditedWorkerProps) {
    super(scope, id);
    const { auditTable, ...queued } = props;
    this.pipeline = new QueuedFunction(this, 'Pipeline', {
      // case 6
      ...queued,
      environment: { ...queued.environment, AUDIT_TABLE: auditTable.tableName },
    });
    auditTable.grantWriteData(this.pipeline.handler);
  }
}
