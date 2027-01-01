import { Controller, Get, UseGuards } from '@nestjs/common';
import { NewGuard } from './new.guard';

@Controller('api')
@UseGuards(NewGuard)
export class NewOrdersController {
  @Get('orders')
  list() {
    return [];
  }
}
