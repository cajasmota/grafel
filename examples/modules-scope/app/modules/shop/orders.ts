import { addItem, total } from "../cart/cart";

export function checkout(): number {
  addItem();
  return total();
}
