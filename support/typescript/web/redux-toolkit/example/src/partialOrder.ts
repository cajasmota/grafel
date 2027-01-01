import type { DeepPartial } from '@reduxjs/toolkit';

export class PartialOrder {
  save(): void {}
}

export function keep(order: DeepPartial<PartialOrder>): void {
  order.save();
}
