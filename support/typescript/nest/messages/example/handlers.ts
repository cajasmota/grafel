import { MessagePattern, EventPattern as OnEvent } from '@nestjs/microservices';

export class Handlers {
  @MessagePattern({ cmd: 'sum' })
  sum() {}

  @MessagePattern({ op: 'sum', version: 1 })
  versionedSum() {}

  @OnEvent('made')
  made() {}
}

function EventPattern(_pattern: string): MethodDecorator {
  return () => {};
}

export class Unrelated {
  @EventPattern('ignored')
  ignore() {}
}
