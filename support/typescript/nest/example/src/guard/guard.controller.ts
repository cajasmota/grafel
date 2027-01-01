import { Controller, Get, SetMetadata, UseGuards } from '@nestjs/common';
import { AlphaGuard, AuditPage, BetaGuard, CatsOnly, ClassGuard, Composed, Audited, Page, RequirePage, Roles } from '../common';
import { PAGE_KEY, Role } from '../keys';

@Controller('guard')
export class GuardController {
  @Get('use')
  @UseGuards(AlphaGuard, BetaGuard)
  use() {}

  @Get('composed')
  @Composed(Page.Audit)
  composed() {}

  @Get('audited')
  @Audited()
  audited() {}

  @Get('open')
  open() {}

  @Get('direct')
  @SetMetadata(PAGE_KEY, Page.Cats)
  direct() {}

  @Get('roles')
  @Roles(Role.Admin)
  roles() {}

  @Get('wrapped')
  @CatsOnly()
  wrapped() {}

  @Get('wrapped-twice')
  @AuditPage(Page.Admin)
  wrappedTwice() {}

  @Get('no-value')
  @Composed()
  noValue() {}
}

@Controller('class')
@UseGuards(ClassGuard)
export class ClassController {
  @Get()
  list() {}
}
