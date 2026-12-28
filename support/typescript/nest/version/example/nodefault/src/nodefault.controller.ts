import { Controller, Get, Version, VERSION_NEUTRAL } from '@nestjs/common';

@Controller('plain')
export class PlainController {
  @Get()
  one() {}

  @Version('3')
  @Get('three')
  three() {}
}

@Controller({ path: 'none', version: VERSION_NEUTRAL })
export class NoneController {
  @Get()
  one() {}
}
