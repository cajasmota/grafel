import { Column, Entity } from 'typeorm';

@Entity('orders')
export class Order {
  @Column() id: number;
  @Column() total: number;
}

@Entity()
export class Invoice {
  @Column() id: number;
}
