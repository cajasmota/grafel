import { App } from 'aws-cdk-lib';
import { ChannelsStack } from '../lib/channels-stack';
import { ConsumersStack } from '../lib/consumers-stack';
import { FlowsStack } from '../lib/flows-stack';
import { suffix } from './names';

// case 1: this file and ./names are ignored by git.
const app = new App();
new ChannelsStack(app, `Channels${suffix}`);
new ConsumersStack(app, 'Consumers');
new FlowsStack(app, 'Flows');
