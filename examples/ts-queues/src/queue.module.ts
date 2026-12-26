import { Dispatcher } from './dispatcher';
import { TASKS } from './tasks';

export class QueueModule {
  constructor(private readonly dispatcher: Dispatcher) {}

  onModuleInit() {
    for (const entry of [1, 2]) { console.log('noop') }
    for (const entry of [
      { name: TASKS.SEND_MAIL, handler: this.mail },
      { name: TASKS.SEND_BILL, handler: this.bill },
    ]) {
      this.dispatcher.register(entry.name, entry.handler);
    }
    for (const entry of [{ name: TASKS.AUDIT, handler: this.audit }]) {
      this.dispatcher.register(entry.name, entry.handler);
    }
  }

  async mail(jobs: unknown) {
    return jobs;
  }

  async bill(jobs: unknown) {
    return jobs;
  }

  async audit(jobs: unknown) {
    return jobs;
  }
}
