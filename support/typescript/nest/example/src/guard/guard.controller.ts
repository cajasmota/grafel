import { Controller, Get, SetMetadata, UseGuards } from '@nestjs/common';
import { AlphaGuard, AuditPage, BetaGuard, CatsOnly, ClassGuard, Composed, Audited, Page, RequirePage, Roles } from '../common';
import { Branch, Checked, First, GuardCycle, Maybe, NoRet, SameBranch, SameTern, Spread, Tern, TernArg, Ternary, Title } from '../common/decorators';
import { Alias, DynamicDefault, FromParts, Outer, Pushed, Reassigned, WithDefault } from '../common';
import { EmptyRest, FromFirst, ImportedList, OnceLocal, Var } from '../common/decorators';
import { Copied, Destructured, EnumDefault, NumberDefault } from '../common/decorators';
import { PAGE_KEY, Role } from '../keys';

declare const choose: boolean;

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

  @Get('alias')
  @Alias(Page.Audit)
  alias() {}

  @Get('default')
  @WithDefault()
  defaultPage() {}

  @Get('override-default')
  @WithDefault(Page.Audit)
  overrideDefault() {}

  @Get('dynamic-default')
  @DynamicDefault()
  dynamicDefault() {}

  @Get('direct-choice')
  @UseGuards(choose ? AlphaGuard : BetaGuard)
  directChoice() {}

  @Get('metadata-choice')
  @RequirePage(choose ? Page.Admin : Page.Cats)
  metadataChoice() {}

  @Get('nested-only')
  @Outer()
  nestedOnly() {}

  @Get('parts')
  @FromParts()
  parts() {}

  @Get('reassigned')
  @Reassigned()
  reassigned() {}

  @Get('pushed')
  @Pushed()
  pushed() {}

  @Get('var')
  @Var(choose)
  variable() {}

  @Get('once-local')
  @OnceLocal()
  onceLocal() {}

  @Get('from-first')
  @FromFirst(Page.Audit)
  fromFirst() {}

  @Get('undefined-default')
  @WithDefault(undefined)
  undefinedDefault() {}

  @Get('imported-list')
  @ImportedList()
  importedList() {}

  @Get('empty-rest')
  @EmptyRest()
  emptyRest() {}

  @Get('destructured')
  @Destructured()
  destructured() {}

  @Get('copied')
  @Copied()
  copied() {}

  @Get('enum-default')
  @EnumDefault()
  enumDefault() {}

  @Get('number-default')
  @NumberDefault()
  numberDefault() {}

  @Get('parenthesized')
  @(Composed)
  parenthesized() {}

  @Get('asserted')
  @(Composed as typeof Composed)
  asserted() {}
}

@Controller('class')
@UseGuards(ClassGuard)
export class ClassController {
  @Get()
  list() {}
}
