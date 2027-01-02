import { SetMetadata, UseGuards, applyDecorators } from '@nestjs/common';
import { AUDIT_KEY, MERGE_KEY, PAGE_KEY, ROLES_KEY, Merge, Page, Role } from '../keys';
import { AuditGuard, AlphaGuard, BetaGuard } from './guards';
import { IMPORTED_PARTS } from './guard-parts';

export const RequirePage = (p: Page) => SetMetadata(PAGE_KEY, p);
export const NeedMerge = (m: Merge) => SetMetadata(MERGE_KEY, m);
export const Composed = (p: Page) => applyDecorators(UseGuards(AuditGuard), RequirePage(p));
export const Audited = () => SetMetadata(AUDIT_KEY, true);
export const Roles = (roles: Role) => SetMetadata(ROLES_KEY, roles);
// Decorators that only wrap another one of the project.
export const CatsOnly = () => RequirePage(Page.Cats);
export function AuditPage(p: Page) {
  return Composed(p);
}

export function Branch(off: boolean) {
  if (off) {
    return applyDecorators();
  }
  return RequirePage(Page.Admin);
}

export const SameBranch = (off: boolean) => {
  if (off) return CatsOnly();
  return RequirePage(Page.Cats);
};

const Fifth = () => CatsOnly();
const Fourth = () => Fifth();
const Third = () => Fourth();
const Second = () => Third();
export const First = () => Second();

export function GuardCycle(): MethodDecorator {
  return OtherCycle();
}

function OtherCycle(): MethodDecorator {
  return applyDecorators(UseGuards(AuditGuard), GuardCycle());
}

export function NoRet(off: boolean) {
  if (off) return RequirePage(Page.Admin);
  return;
}

export function Maybe(off: boolean) {
  if (off) return RequirePage(Page.Admin);
}

export function Ternary(off: boolean) {
  return off ? RequirePage(Page.Admin) : RequirePage(Page.Cats);
}

export const Tern = (off: boolean) => off ? applyDecorators() : UseGuards(AlphaGuard);
export const TernArg = (off: boolean) => applyDecorators(off ? UseGuards(BetaGuard) : UseGuards(AlphaGuard));
export const SameTern = (off: boolean) => applyDecorators(off ? UseGuards(AlphaGuard) : UseGuards(AlphaGuard));
export const Spread = (off: boolean) => applyDecorators(...(off ? [] : [UseGuards(AlphaGuard)]));

function Header() { return SetMetadata('header', true); }

export function Title(t: string) {
  if (t) return SetMetadata('title', t);
  return Header();
}

export function Checked(x: boolean) {
  if (!x) throw new Error();
  return UseGuards(AlphaGuard);
}

export const Alias = Composed;
export const WithDefault = (p: Page = Page.Admin) => RequirePage(p);
export const FromFirst = (a: Page, b = a) => RequirePage(b);

declare function pick(): Page;
export const DynamicDefault = (p: Page = pick()) => RequirePage(p);

export function Outer() {
  const inner = () => { return UseGuards(AlphaGuard); };
  inner();
}

const PARTS = [UseGuards(AlphaGuard)];
export const FromParts = () => applyDecorators(...PARTS);
export const ImportedList = () => applyDecorators(...IMPORTED_PARTS);
export const EmptyRest = (...parts: MethodDecorator[]) => applyDecorators(UseGuards(AlphaGuard), ...parts);

export function Var(off: boolean) {
  let d = UseGuards(AlphaGuard);
  if (off) { d = UseGuards(BetaGuard); }
  return d;
}

export function OnceLocal() {
  const d = UseGuards(AlphaGuard);
  return d;
}

export function Reassigned() {
  let parts = [UseGuards(AlphaGuard)];
  parts = [UseGuards(BetaGuard)];
  return applyDecorators(...parts);
}

export function Pushed() {
  const parts = [];
  parts.push(UseGuards(AlphaGuard));
  return applyDecorators(...parts);
}

export function Destructured() {
  let d = UseGuards(AlphaGuard);
  [d] = [UseGuards(BetaGuard)];
  return d;
}

export function Copied() {
  const parts = [UseGuards(AlphaGuard), UseGuards(BetaGuard)];
  parts.copyWithin(0, 1);
  return applyDecorators(...parts);
}

declare function chooseNum(): number;
enum NumericPage { Fixed = 1, Runtime = chooseNum() }
const NUM = 123;
export const EnumDefault = (p: number = NumericPage.Runtime) => SetMetadata(PAGE_KEY, p);
export const NumberDefault = (p: number = NUM) => SetMetadata(PAGE_KEY, p);
