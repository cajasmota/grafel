import { InjectQueue, Processor, WorkerHost } from '@nestjs/bullmq';
import { InjectQueue as InjectBull, Processor as BullProcessor, Process } from '@nestjs/bull';
import { Queue } from 'bullmq';
import type { Queue as BullQueue } from 'bull';
import { MAIL } from './queue-names';

declare const unknownQueue: string;
const directQueue = new Queue('mail');

export function enqueue() {
  return directQueue.add('welcome', {});
}

export class Mailer {
  constructor(@InjectQueue(MAIL) private readonly q: Queue,
              @InjectBull('legacy') private readonly old: BullQueue,
              @InjectQueue(unknownQueue) private readonly unknown: Queue) {}

  enqueue() { return this.q.add('welcome', {}); }
  enqueueLegacy() { return this.old.add({}); }
  enqueueUnknown() { return this.unknown.add('welcome', {}); }
}

@Processor(MAIL)
export class MailWorker extends WorkerHost {
  async process() {}
  async helper() {}
}

@Processor('not-a-worker')
export class NotAWorker {
  async process() {}
}

@BullProcessor('legacy')
export class LegacyWorker {
  @Process()
  welcome() {}

  @Process('reminder')
  reminder() {}

  helper() {}
}

@Processor(unknownQueue)
export class UnknownWorker extends WorkerHost {
  async process() {}
}
