import { Controller, Get, Param } from '@nestjs/common';
@Controller('api/v1')
export class SyncController {
  @Get('stage-sync')
  list() { return []; }
  @Get('items/:id')
  one(@Param('id') id: string) { return id; }
}
