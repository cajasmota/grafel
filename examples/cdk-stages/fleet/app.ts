import { App } from 'aws-cdk-lib';
import { Shop } from './shop';
const app = new App();
// Stacks made in a loop over a configuration.
const stages = [{ stage: 'dev', memory: 128 }, { stage: 'staging', memory: 512 }, { stage: 'prod', memory: 512 }];
for (const c of stages) new Shop(app, `Shop-${c.stage}`, c);
