import { Controller, Get } from '@nestjs/common';

@Controller('open')
export class OpenController {
  @Get()
  one() {}
}
