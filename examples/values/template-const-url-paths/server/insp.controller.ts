import { Controller, Get, Delete, Param } from '@nestjs/common';
@Controller('inspections')
export class InspController {
  @Get(':id')
  one(@Param('id') id: string) { return id; }
  @Delete(':id')
  remove(@Param('id') id: string) { return id; }
}
