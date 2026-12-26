import * as path from 'node:path';
import { GoFunction, GoFunctionProps } from '@aws-cdk/aws-lambda-go-alpha';
import { Construct } from 'constructs';
import { GO_DEFAULTS, SERVICES_DIR } from '../config';
import { baseEnv } from '../env';

export type GoServiceProps = Omit<GoFunctionProps, 'entry'> & {
  readonly service: string;
};

export class GoService extends Construct {
  public readonly fn: GoFunction;

  constructor(scope: Construct, id: string, props: GoServiceProps) {
    super(scope, id);
    // case 7: destructuring with a default and a rest element.
    const { service, environment = {}, ...rest } = props;
    this.fn = new GoFunction(this, 'Fn', {
      // case 6: spread props over the defaults.
      ...GO_DEFAULTS,
      ...rest,
      // case 33, case 37
      entry: path.join(SERVICES_DIR, 'cmd', service),
      environment: { ...baseEnv(this), ...environment },
    });
  }
}
