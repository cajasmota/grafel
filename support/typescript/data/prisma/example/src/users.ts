import { prisma } from './db';

// A client made at the top of another file and imported here.
export function userCount() { return prisma.user.count(); }
export function removeUser(id: number) { return prisma.user.delete({ where: { id } }); }
