import { App } from 'aws-cdk-lib';
import { OrderStack } from './stack';
const app = new App();
new OrderStack(app, 'orders');
