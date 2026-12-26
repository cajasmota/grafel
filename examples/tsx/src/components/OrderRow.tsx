import { Order, formatTotal } from "../types";

export const OrderRow = ({ order }: { order: Order }) => <li>{formatTotal(order)}</li>;
