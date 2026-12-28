import { Controller, Get } from '@nestjs/common';

@Controller('inspections')
export class InspectionsController {
  @Get(':id')
  one() { return 1; }
}
