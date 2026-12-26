import { Order } from "./types";

export class Store {
  private rows: Order[] = [];

  first(): Order | undefined {
    return this.rows[0];
  }
}

export const total = (n: number): number => n * 2;
