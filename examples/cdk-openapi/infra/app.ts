import * as fs from 'fs';
import * as path from 'path';
import * as yaml from 'yaml';
import { App, Stack } from 'aws-cdk-lib';
import { OpenApiBuilder } from 'aws-cdk-lib/aws-apigateway';
import { GoFunction } from '@aws-cdk/aws-lambda-go-alpha';
import { Construct } from 'constructs';

const spec = yaml.load(fs.readFileSync(path.join(__dirname, '../specs/orders.yaml'), 'utf8')) as any;
const builder = new OpenApiBuilder(spec);

export const addLambdaExtension = (path: string, builder: any, region: string, account: string, funcName: string, httpMethod: string) => {
  let v = builder.getSpec().paths[path];
  if (!v || !v[httpMethod]) return;
  v[httpMethod]!["x-amazon-apigateway-integration"] = { httpMethod: "POST", type: "aws_proxy",
    uri: `arn:aws:apigateway:us-west-2:lambda:path/2015-03-31/functions/arn:aws:lambda:${region}:${account}:function:${funcName}/invocations` };
};

class ApiStack extends Stack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    const region = 'us-west-2';
    const account = '111111111111';
    const prefix = 'shop';
    new GoFunction(this, 'Search', {
      entry: 'services/search',
      functionName: `${prefix}-orders-search`,
    });
    addLambdaExtension("/search", builder, region, account, `${prefix}-orders-search`, "post");
    addLambdaExtension(process.env.UNKNOWN_PATH ?? "", builder, region, account, `${prefix}-orders-search`, "post");
    addLambdaExtension("/search", builder, region, account, `${prefix}-orders-search`, "options");
  }
}

new ApiStack(new App(), 'ApiStack');
