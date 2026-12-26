import { money } from "./format.js";

export class Store {
  constructor() {
    this.items = [];
  }

  total() {
    return this.items.reduce((a, b) => a + b, 0);
  }

  show() {
    return money(this.total());
  }
}
