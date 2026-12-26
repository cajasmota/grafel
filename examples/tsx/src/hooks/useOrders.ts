import { Order } from "../types";

export function useOrders(limit: number): Order[] {
  return [];
}

export const useCount = (xs: Order[]) => xs.length;
