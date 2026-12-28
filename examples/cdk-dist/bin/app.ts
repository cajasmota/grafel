import { App } from 'aws-cdk-lib';
import { OrdersStack } from '../lib/api-stack';
import { AmbiguousStack } from '../ambiguous/lib/ambiguous-stack';
import { MissingStack } from '../missing-handler/lib/missing-stack';
import { DefaultedStack } from '../defaulted/lib/defaulted-stack';

const app = new App();
new OrdersStack(app, 'Orders');
new AmbiguousStack(app, 'Ambiguous');
new MissingStack(app, 'Missing');
new DefaultedStack(app, 'Defaulted');
