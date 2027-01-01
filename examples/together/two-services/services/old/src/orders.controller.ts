import { Controller, Get, UseGuards } from '@nestjs/common';
import { OldGuard } from './old.guard';

@Controller('api')
@UseGuards(OldGuard)
export class OldOrdersController {
  @Get('orders')
  list() {
    return [];
  }
}
