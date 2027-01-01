import { Controller, Get } from '@nestjs/common';
import { Page, RequirePage } from '../common';

@Controller('cats')
@RequirePage(Page.Admin)
export class CatsController {
  @Get()
  @RequirePage(Page.Cats)
  list() {
    return [];
  }

  @Get('inherit')
  inherit() {
    return [];
  }
}
