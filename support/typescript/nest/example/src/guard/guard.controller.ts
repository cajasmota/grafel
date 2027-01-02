import { Controller, Get, SetMetadata, UseGuards } from '@nestjs/common';
import { AlphaGuard, AuditPage, BetaGuard, CatsOnly, ClassGuard, Composed, Audited, Page, RequirePage, Roles } from '../common';
import { Branch, Checked, First, GuardCycle, Maybe, NoRet, SameBranch, SameTern, Spread, Tern, TernArg, Ternary, Title } from '../common/decorators';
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

  @Get('branch')
  @Branch(true)
  branch() {}

  @Get('same-branch')
  @SameBranch(true)
  sameBranch() {}

  @Get('six-wrappers')
  @First()
  sixWrappers() {}

  @Get('cycle')
  @GuardCycle()
  cycle() {}

  @Get('no-ret')
  @NoRet(true)
  noRet() {}

  @Get('maybe')
  @Maybe(true)
  maybe() {}

  @Get('ternary')
  @Ternary(true)
  ternary() {}

  @Get('tern')
  @Tern(true)
  tern() {}

  @Get('tern-arg')
  @TernArg(true)
  ternArg() {}

  @Get('same-tern')
  @SameTern(true)
  sameTern() {}

  @Get('spread')
  @Spread(true)
  spread() {}

  @Get('title')
  @Title('title')
  title() {}

  @Get('checked')
  @Checked(true)
  checked() {}
}

@Controller('class')
@UseGuards(ClassGuard)
export class ClassController {
  @Get()
  list() {}
}
