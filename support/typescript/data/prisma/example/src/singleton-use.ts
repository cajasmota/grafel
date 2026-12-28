import { prisma } from './singleton';

export function listLinks() { return prisma.link.findMany({}); }
export function addLink() { return prisma.link.create({ data: {} }); }
