import { Controller, Get, Version } from '@nestjs/common';

@Controller('states')
export class StatesController {
  @Get()
  all() {}

  @Version('2')
  @Get('new')
  two() {}
}
