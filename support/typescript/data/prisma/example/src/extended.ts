import { PrismaClient } from '@prisma/client';

export const extended = new PrismaClient().$extends({});

export function findLinks() { return extended.link.findMany({}); }
