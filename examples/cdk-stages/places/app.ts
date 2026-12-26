import { App, Stack, StackProps } from 'aws-cdk-lib';
import * as sns from 'aws-cdk-lib/aws-sns';
import { Construct } from 'constructs';

class Edge extends Stack {
  constructor(scope: Construct, id: string, props: StackProps) {
    super(scope, id, props);
    new sns.Topic(this, 'Alerts');
  }
}
const app = new App();
new Edge(app, 'EdgeEU', { env: { account: '111111111111', region: 'eu-west-1' } });
new Edge(app, 'EdgeUS', { env: { account: '111111111111', region: 'us-east-1' } });
