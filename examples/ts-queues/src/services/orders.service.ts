import { Dispatcher } from '../dispatcher';
import { TASKS } from '../tasks';

export class OrdersService {
  constructor(private readonly dispatcher: Dispatcher) {}

  async place(id: string) {
    await this.dispatcher.dispatch(TASKS.SEND_MAIL, { id });
  }
}
