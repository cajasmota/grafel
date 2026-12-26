import { Injectable } from '@nestjs/common';
import PgBoss from 'pg-boss';
import { AUDIT_QUEUE, NIGHTLY_CRON, ORDERS_QUEUE } from '../queues';

@Injectable()
export class OrderJobs {
  constructor(private readonly boss: PgBoss) {}

  async enqueue(id: number) {
    await this.boss.send(ORDERS_QUEUE, { id });
    await this.boss.publish(AUDIT_QUEUE, { id });
  }

  async start() {
    await this.boss.work(ORDERS_QUEUE, async (job: unknown) => this.handle(job));
    await this.boss.work(AUDIT_QUEUE, this.handle);
  }

  async configure() {
    await this.boss.schedule(ORDERS_QUEUE, NIGHTLY_CRON);
  }

  private async handle(job: unknown) {
    return job;
  }
}
