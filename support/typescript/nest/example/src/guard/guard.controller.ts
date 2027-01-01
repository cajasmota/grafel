import { Controller, Get, SetMetadata, UseGuards } from '@nestjs/common';
import { AlphaGuard, BetaGuard, ClassGuard, Composed, Audited, Page, RequirePage } from '../common';
import { PAGE_KEY } from '../keys';

@Controller('guard')
export class GuardController {
  @Get('use')
  @UseGuards(AlphaGuard, BetaGuard)
  use() {}

  @Get('composed')
  @Composed()
  composed() {}

  @Get('audited')
  @Audited()
  audited() {}

  @Get('open')
  open() {}

  @Get('direct')
  @SetMetadata(PAGE_KEY, Page.Cats)
  direct() {}
}

@Controller('class')
@UseGuards(ClassGuard)
export class ClassController {
  @Get()
  list() {}
}
