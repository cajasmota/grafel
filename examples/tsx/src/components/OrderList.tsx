import React from "react";
import { Order } from "../types";
import { useOrders, useCount } from "../hooks/useOrders";
import { OrderRow } from "./OrderRow";

export interface OrderListProps {
  limit: number;
  title?: string;
}

export function OrderList(props: OrderListProps) {
  const orders = useOrders(props.limit);
  const n = useCount(orders);
  if (orders.length === 0) return <Empty />;
  return (
    <ul title={String(n)}>
      {orders.map((o: Order) => <OrderRow key={o.id} order={o} />)}
    </ul>
  );
}

export function Empty() {
  return <p>no orders</p>;
}

export default OrderList;
