export const CREATED = 'order.created';

export class PortfolioChangedEvent {
  public static getName() { return 'portfolio.changed'; }
  static withParameter(_name: string) { return 'order.parameter'; }
  static withExtraStatement() { console.log('called'); return 'order.side-effect'; }
  getNameFromInstance() { return 'order.instance'; }
}

export function cancelled() { return 'order.cancelled'; }

export enum Events {
  Created = 'order.created',
  Paid = 'order.paid',
}

export enum CronTimes {
  AtNoon = '0 12 * * *',
}
