import { PrismaClient } from '@prisma/client';

export const makeClient = () => new PrismaClient();
