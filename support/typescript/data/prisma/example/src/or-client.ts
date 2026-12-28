import { PrismaClient } from '@prisma/client';

export const orClient = globalThis.prisma || new PrismaClient();

export function countLinks() { return orClient.link.count(); }
