import { App } from 'aws-cdk-lib';
import { Site } from '../shared/site';
const app = new App();
new Site(app, 'Site', { stage: 'Production' });
