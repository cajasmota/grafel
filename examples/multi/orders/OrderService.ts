import { Order } from './Order';

export class OrderService {
  create(order: Order): number { return order.total(); }
}
