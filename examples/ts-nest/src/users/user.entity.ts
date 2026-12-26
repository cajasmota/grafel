import { Column, Entity } from 'typeorm';
abstract class Named { first: string; abstract isActive(): boolean; fullName(): string { return this.first; } }
@Entity('users')
export class User extends Named { @Column() id: number; isActive() { return this.id > 0; } rename(n: string): User { return this; } }
