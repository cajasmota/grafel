import { create } from "zustand";
import { createContext, createSlice } from "@reduxjs/toolkit";

export interface OrdersState {
  count: number;
  load: () => void;
}

export function fetchOrders() {
  return 1;
}

export function storeLoaded(data: number) {
  return data;
}

export function reset(state: OrdersState) {
  state.count = 0;
}

export const useOrders = create<OrdersState>()((set, get) => ({
  count: 0,
  load: async () => {
    const data = await fetchOrders();
    storeLoaded(data);
  },
}));

export const ordersSlice = createSlice({
  name: "orders",
  reducers: {
    add(state: OrdersState) {
      reset(state);
    },
  },
});

export const OrdersContext = createContext<OrdersState | null>(null);
