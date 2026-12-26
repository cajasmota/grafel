export interface Order {
  id: string;
  total: number;
}

export type Status = "open" | "paid";

export function formatTotal(o: Order): string {
  return `${o.total}`;
}
