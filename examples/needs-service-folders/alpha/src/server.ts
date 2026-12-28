import { Controller, Get } from '@nestjs/common';

@Controller('api/v1')
export class AlphaController {
  @Get('items')
  items() { return 1; }

  @Get('users')
  users() { return 1; }
}
