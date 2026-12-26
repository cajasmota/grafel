import { Controller, Get } from '@nestjs/common';

@Controller('items')
export class ItemsController {
  @Get(':id')
  one() { return 1; }

  @Get(':id(\\d+)')
  byNumber() { return 1; }

  @Get(':id?')
  maybe() { return 1; }

  @Get('*')
  any() { return 1; }

  @Get(':')
  bad() { return 1; }
}
