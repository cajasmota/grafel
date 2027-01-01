import { Dispatcher } from '../dispatcher';
import { TASKS } from '../tasks';

export class BillingService {
  constructor(private readonly dispatcher: Dispatcher) {}

  async invoice(id: string) {
    await this.dispatcher.dispatch(TASKS.SEND_MAIL, { id });
  }
}
