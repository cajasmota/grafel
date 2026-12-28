import { PrismaClient } from '@prisma/client';

const make = () => new PrismaClient();
export const prisma = global.prisma ?? make();
