import { PrismaClient } from '@prisma/client';
import { makeClient } from './factory';

export const imported = global.prisma ?? makeClient();

export function countImported() { return imported.link.count(); }

class OtherClient { link = { findMany() { return []; } }; }
const makeOther = () => new OtherClient();
export const fake = global.prisma ?? makeOther();
export function fakeLinks() { return fake.link.findMany(); }
