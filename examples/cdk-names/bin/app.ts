import { App } from 'aws-cdk-lib';
import { NamingStack } from '../lib/stack';

const app = new App();
new NamingStack(app, 'Naming');
