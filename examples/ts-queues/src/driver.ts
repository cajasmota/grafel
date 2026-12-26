import PgBoss from 'pg-boss';

export interface QueueDriver {
  send(queue: string, job: unknown): Promise<void>;
  register(queue: string, handler: (jobs: unknown) => Promise<void>): Promise<void>;
}

export class PgBossDriver implements QueueDriver {
  private readonly boss: PgBoss = new PgBoss('postgres://localhost/jobs');

  async send(queue: string, job: unknown) {
    await this.boss.send({ name: queue, data: job });
  }

  async register(queue: string, handler: (jobs: unknown) => Promise<void>) {
    await this.boss.work<object>(queue, async (jobs) => handler(jobs));
  }
}

export function notify(notifier: { send(message: string): void }, res: { send(body: string): void }) {
  notifier.send('hello');
  res.send('ok');
}

export class PlainSender {
  private boss = { send(message: string) {} };

  shout() {
    this.boss.send('should-not-link');
  }
}

export function unresolvedSend(flag: boolean) {
  const m = 'not-a-queue';
  const x = flag ? { send: m } : { send: m };
  x.send('world');
}
