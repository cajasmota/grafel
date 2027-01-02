import { EventEmitter2, OnEvent } from '@nestjs/event-emitter';

export class CustomOrders {
  fireParts(bus: EventEmitter2) {
    bus.emit(['order', 'custom']);
    bus.emit('order.customText');
  }

  @OnEvent(['order', 'custom'])
  onParts() {}

  @OnEvent('order.customText')
  onText() {}
}
