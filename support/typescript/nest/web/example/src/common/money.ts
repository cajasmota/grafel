export class Money { constructor(readonly cents: number) {} add(o: Money): Money { return new Money(this.cents + o.cents); } format() { return `${this.cents}`; } }
export const rates = { usd(): number { return 1; }, eur: () => 2 };
export default class Wallet { private cash = new Money(1); show() { return this.cash.add(new Money(2)).format(); } }
