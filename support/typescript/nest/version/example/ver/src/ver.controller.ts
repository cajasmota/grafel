import { Controller, Get } from '@nestjs/common';

@Controller('thing')
export class ThingController {
  @Get()
  one() {}
}
