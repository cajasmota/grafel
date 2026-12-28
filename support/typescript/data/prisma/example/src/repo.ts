import { PrismaClient } from '@prisma/client';

export class Repo {
  private prisma: PrismaClient;
  constructor() { this.prisma = new PrismaClient(); }
  list() { return this.prisma.orderBase.findMany({}); }
  add(d: any) { return this.prisma.orderItem.create({ data: d }); }
  both() { return this.prisma.$transaction([this.prisma.orderBase.count(), this.prisma.orderItem.deleteMany()]); }
  // A project object with the same shape as a model: nothing.
  notAModel(d: any) { return ledger.user.create({ data: d }); }
}

const ledger = { user: { create(d: any) { return d; } } };
