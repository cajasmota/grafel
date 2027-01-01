import { Column, Entity } from 'typeorm';
import * as typeorm from 'typeorm';

function ManyToOne(..._args: unknown[]) {
  return (_target: unknown, _key: string) => {};
}

@Entity('shelf')
export class Shelf {
  @Column() id: number;
  @ManyToOne(() => Shelf) next: Shelf;
  @typeorm.ManyToOne(() => Shelf) prev: Shelf;
}
