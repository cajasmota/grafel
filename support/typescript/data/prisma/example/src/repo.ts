import { PrismaClient, Prisma } from '@prisma/client';

export class Repo {
  private prisma: PrismaClient;
  constructor() { this.prisma = new PrismaClient(); }
  list() { return this.prisma.orderBase.findMany({}); }
  add(d: any) { return this.prisma.orderItem.create({ data: d }); }
  both() { return this.prisma.$transaction([this.prisma.orderBase.count(), this.prisma.orderItem.deleteMany()]); }
  inside() { return this.prisma.$transaction(async tx => { await tx.orderItem.update({}); }); }
  typed() { return this.prisma.$transaction(async (tx: Prisma.TransactionClient) => tx.orderBase.count()); }
  inTx(tx: Prisma.TransactionClient) { return tx.orderItem.create({ data: {} }); }
  viaMethod() { return this.prisma.$transaction(tx => this.inTx(tx)); }
  raw(id: number) { return this.prisma.$queryRaw`SELECT * FROM shipments WHERE id = ${id}`; }
  rawSql() { return this.prisma.$queryRaw(Prisma.sql`SELECT id FROM invoices`); }
  exec() { return this.prisma.$executeRawUnsafe('DELETE FROM shipments'); }
  // A project object with the same shape as a model: nothing.
  notAModel(d: any) { return ledger.user.create({ data: d }); }
}

const ledger = { user: { create(d: any) { return d; } } };
