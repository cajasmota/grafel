import * as path from 'node:path';
import { Fn, Stack, StackProps } from 'aws-cdk-lib';
import { Table, AttributeType } from 'aws-cdk-lib/aws-dynamodb';
import { Cluster, ContainerImage, FargateTaskDefinition } from 'aws-cdk-lib/aws-ecs';
import { CfnPipe } from 'aws-cdk-lib/aws-pipes';
import { Queue } from 'aws-cdk-lib/aws-sqs';
import { CfnStateMachine, Chain, Choice, Condition, DefinitionBody, Fail, Map, Parallel, Pass, StateMachine, Succeed, Wait, WaitTime } from 'aws-cdk-lib/aws-stepfunctions';
import { CallAwsService, DynamoPutItem, LambdaInvoke, SqsSendMessage, StepFunctionsStartExecution } from 'aws-cdk-lib/aws-stepfunctions-tasks';
import { Rule, Schedule } from 'aws-cdk-lib/aws-events';
import { SfnStateMachine } from 'aws-cdk-lib/aws-events-targets';
import { Construct } from 'constructs';
import { handlerFn } from './fn';

export class FlowsStack extends Stack {
  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);

    const reserveFn = handlerFn(this, 'ReserveFn', 'reserve');
    const chargeFn = handlerFn(this, 'ChargeFn', 'charge');
    const shipFn = handlerFn(this, 'ShipFn', 'ship');
    const refundFn = handlerFn(this, 'RefundFn', 'refund');
    const unusedFn = handlerFn(this, 'UnusedFn', 'unused');
    const notices = new Queue(this, 'Notices');
    const failures = new Queue(this, 'Failures');
    const ledger = new Table(this, 'Ledger', { partitionKey: { name: 'id', type: AttributeType.STRING } });

    // case 9: two machines in one file, each with its own functions only (#6012).
    const returns = new CfnStateMachine(this, 'Returns', {
      roleArn: 'arn:aws:iam::111111111111:role/flows',
      definitionString: Fn.sub(require('fs').readFileSync('flows/none.json', 'utf8'), {}),
    });
    const definition = require('fs').readFileSync(path.join(__dirname, '../flows/returns.asl.json'));
    const returnsAsText = new CfnStateMachine(this, 'ReturnsAsText', {
      roleArn: 'arn:aws:iam::111111111111:role/flows',
      definitionString: definition.toString(),
      definitionSubstitutions: { RefundArn: refundFn.functionArn, NoticeUrl: notices.queueUrl },
    });
    const returnsFromFile = new StateMachine(this, 'ReturnsFlow', {
      definitionBody: DefinitionBody.fromFile(path.join(__dirname, '../flows/returns.asl.json')),
      definitionSubstitutions: { RefundArn: refundFn.functionArn, NoticeUrl: notices.queueUrl },
    });

    const reserve = new LambdaInvoke(this, 'Reserve', { lambdaFunction: reserveFn });
    const charge = new LambdaInvoke(this, 'Charge', { lambdaFunction: chargeFn });
    const giveUp = new SqsSendMessage(this, 'GiveUp', { queue: failures, messageBody: undefined as any });
    charge.addCatch(giveUp);
    const check = new Choice(this, 'InStock?');
    const none = new Fail(this, 'NoStock');
    const record = new DynamoPutItem(this, 'Record', { table: ledger, item: {} });
    const pack = new Map(this, 'PackEach');
    pack.itemProcessor(new LambdaInvoke(this, 'Pack', { lambdaFunction: shipFn }));
    const fan = new Parallel(this, 'Announce');
    fan.branch(
      new SqsSendMessage(this, 'Mail', { queue: notices, messageBody: undefined as any }),
      new CallAwsService(this, 'Count', {
        service: 'dynamodb', action: 'updateItem', iamResources: [ledger.tableArn], parameters: { TableName: ledger.tableName },
      }),
    );
    const later = new Wait(this, 'Later', { time: WaitTime.duration(undefined as any) });
    check.when(Condition.booleanEquals('$.ok', true), charge.next(record).next(pack).next(fan))
      .otherwise(none);
    const order = new StateMachine(this, 'OrderFlow', {
      definitionBody: DefinitionBody.fromChainable(reserve.next(check)),
    });

    const nightly = new StateMachine(this, 'NightlyFlow', {
      definition: Chain.start(new Pass(this, 'Begin')).next(later).next(
        new StepFunctionsStartExecution(this, 'RunOrders', { stateMachine: order }),
      ).next(new Succeed(this, 'Done')),
    });
    new Rule(this, 'Night', { schedule: Schedule.expression('rate(1 day)'), targets: [new SfnStateMachine(nightly)] });
    order.grantStartExecution(unusedFn);
    unusedFn.addEnvironment('ORDER_FLOW_ARN', order.stateMachineArn);

    // case 10: a pipe with its source, filter, enrichment and target.
    const enrichFn = handlerFn(this, 'EnrichFn', 'enrich');
    const orders = new Queue(this, 'Orders');
    new CfnPipe(this, 'OrderPipe', {
      roleArn: 'arn:aws:iam::111111111111:role/pipe',
      source: orders.queueArn,
      sourceParameters: { filterCriteria: { filters: [{ pattern: '{"body":{"type":["order"]}}' }] } },
      enrichment: enrichFn.functionArn,
      target: order.stateMachineArn,
    });

    // case 11: a task role is granted, twice for the same table.
    const task = new FargateTaskDefinition(this, 'Sweeper');
    task.addContainer('app', { image: ContainerImage.fromRegistry('x'), environment: { LEDGER_TABLE: ledger.tableName } });
    ledger.grantReadData(task.taskRole);
    ledger.grantReadData(task.taskRole);
  }
}
