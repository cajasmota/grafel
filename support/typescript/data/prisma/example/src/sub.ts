import { PrismaClient } from '@prisma/client';

export class Db extends PrismaClient {
  readUsers() { return this.user.findMany(); }
}

export function viaObject(db: Db) { return db.user.findMany(); }
