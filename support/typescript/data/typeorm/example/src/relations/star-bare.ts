import { Column, Entity } from 'typeorm';
import * as typeorm from 'typeorm';

@Entity('rack')
export class Rack {
  @Column() id: number;
  @ManyToOne(() => Rack) bare: Rack;
  @typeorm.OneToOne(() => Rack) linked: Rack;
}
