import { Controller, Get } from '@nestjs/common';
@Controller('buildings')
export class BuildingsController {
  @Get()
  list() { return []; }
}
