import { Controller, Get } from '@nestjs/common';

@Controller('api/v1')
export class BetaController {
  @Get('items')
  items() { return 1; }
}
