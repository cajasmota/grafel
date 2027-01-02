import { SetMetadata, UseGuards, applyDecorators } from '@nestjs/common';
import { AUDIT_KEY, MERGE_KEY, PAGE_KEY, ROLES_KEY, Merge, Page, Role } from '../keys';
import { AuditGuard, AlphaGuard, BetaGuard } from './guards';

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
