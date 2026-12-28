import { Controller, Get } from '@nestjs/common';

@Controller('headed')
export class HeadedController {
  @Get()
  one() {}
}
