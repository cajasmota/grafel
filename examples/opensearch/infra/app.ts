import { App, Stack } from 'aws-cdk-lib';
import { GoFunction } from '@aws-cdk/aws-lambda-go-alpha';
import { Construct } from 'constructs';
import { options } from './config';

class SearchStack extends Stack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new GoFunction(this, "Search", { entry: "src/search", environment: { OPENSEARCH_INDEX: "visits" } });
    new GoFunction(this, "Fill", { entry: "src/fill", environment: { OPENSEARCH_INDEX: `${options.index}` } });
  }
}

new SearchStack(new App(), 'Search');
