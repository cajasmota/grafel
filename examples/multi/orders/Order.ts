@Entity('orders')
export class Order {
  price: number = 0;

  total(): number { return this.price; }
}
