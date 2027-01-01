import { SetMetadata, UseGuards, applyDecorators } from '@nestjs/common';
import { AUDIT_KEY, MERGE_KEY, PAGE_KEY, Merge, Page } from '../keys';
import { ApiGuard } from './guards';

export const RequirePage = (p: Page) => SetMetadata(PAGE_KEY, p);
export const NeedMerge = (m: Merge) => SetMetadata(MERGE_KEY, m);
export const Composed = () => applyDecorators(UseGuards(ApiGuard), RequirePage(Page.Cats));
export const Audited = () => SetMetadata(AUDIT_KEY, true);
