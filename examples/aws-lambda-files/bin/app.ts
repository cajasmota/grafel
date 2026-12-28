import { App } from 'aws-cdk-lib';
import { FnStack } from '../lib/stack';

const app = new App();
new FnStack(app, 'Fns');
