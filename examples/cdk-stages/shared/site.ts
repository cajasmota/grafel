import { Stack } from 'aws-cdk-lib';
import * as s3 from 'aws-cdk-lib/aws-s3';
import { Construct } from 'constructs';

export class Site extends Stack {
  constructor(scope: Construct, id: string, props: { stage: string }) {
    super(scope, id, props);
    new s3.Bucket(this, 'Pages');
  }
}
