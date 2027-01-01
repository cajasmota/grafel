import { QueueDriver } from './driver';

class Mailer {
  send(message: string) {}
}

export class Notifier {
  constructor(private readonly driver: Mailer) {}

  ping() {
    this.driver.send('hello-world');
  }
}

export class Dispatcher {
  constructor(private readonly driver: QueueDriver) {}

  dispatch(task: string, payload: unknown) {
    return this.driver.send(task, payload);
  }

  register(task: string, handler: (jobs: unknown) => Promise<void>) {
    return this.driver.register(task, handler);
  }
}
