import { Controller, Get, Post, Version, VERSION_NEUTRAL } from '@nestjs/common';

@Controller('health')
export class HealthController {
  @Get()
  check() {}
}

@Controller('health/check')
export class HealthCheckController {
  @Get()
  check() {}
}

@Controller('ping')
export class PingController {
  @Get()
  get() {}

  @Post()
  post() {}
}

@Controller({ path: 'raw', version: VERSION_NEUTRAL })
export class RawController {
  @Get()
  raw() {}
}

@Controller('both')
export class BothController {
  @Version(['1', '2'])
  @Get()
  both() {}
}
