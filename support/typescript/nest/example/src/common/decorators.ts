import { SetMetadata, UseGuards, applyDecorators } from '@nestjs/common';
import { AUDIT_KEY, MERGE_KEY, PAGE_KEY, ROLES_KEY, Merge, Page, Role } from '../keys';
import { AuditGuard } from './guards';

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
