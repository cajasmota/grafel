import { EventEmitter2, OnEvent as Listen } from '@nestjs/event-emitter';
import { EventEmitter2 as Emitter } from 'eventemitter2';
import { cancelled, CREATED, Events, PortfolioChangedEvent } from './names';

export class Orders {
  constructor(private readonly events: EventEmitter2, private readonly asyncEvents: Emitter) {}

  fire(x: unknown) {
    this.events.emit('order.created', x);
    this.events.emit(Events.Paid, x);
  }

  fireKnown(x: unknown) {
    this.events.emit(CREATED, x);
  }

  async fireAsync(x: unknown) {
    await this.asyncEvents.emitAsync(Events.Created, x);
  }

  @Listen('order.created')
  on() {}

  @Listen(Events.Paid)
  paid() {}

  @Listen('order.*')
  audit() {}

  dynamic(event: string, x: unknown) {
    this.events.emit(event, x);
  }

  firePortfolio() {
    this.events.emit(PortfolioChangedEvent.getName(), new PortfolioChangedEvent());
    this.events.emit(cancelled());
    this.events.emit(PortfolioChangedEvent.withParameter('ignored'));
    this.events.emit(PortfolioChangedEvent.withExtraStatement());
    this.events.emit(new PortfolioChangedEvent().getNameFromInstance());
  }

  @Listen(PortfolioChangedEvent.getName())
  onPortfolio() {}

  fireParts() {
    this.events.emit(['order', 'created']);
  }

  @Listen(['order', 'created'])
  onParts() {}

  fireChanged() {
    let topic = 'order.first';
    topic = 'order.second';
    this.events.emit(topic);
  }
}
