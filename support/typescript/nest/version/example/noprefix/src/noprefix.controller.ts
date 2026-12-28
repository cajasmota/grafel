import { Controller, Get } from '@nestjs/common';

@Controller('bare')
export class BareController {
  @Get()
  one() {}
}
