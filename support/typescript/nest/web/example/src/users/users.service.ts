import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { User } from './user.entity';
import Wallet, { rates } from '../common/money';
import { Cash, Maybe } from '../common';
import * as q from '../query/builder';

@Injectable()
export class UsersService {
  private readonly wallet = new Wallet();
  constructor(@InjectRepository(User) private readonly repo: Repository<User>) {}
  async find(id: number): Promise<Maybe<User>> { return this.repo.findOne({ where: { id } }); }
  async names(): Promise<string[]> {
    const all = await this.repo.find();
    all.filter((u) => u.isActive()).map((u) => u.fullName());
    for (const u of all) { u.rename('x').fullName(); }
    const [first, second] = await Promise.all([this.find(1), this.find(2)]);
    first?.fullName(); second!.isActive();
    const { cash } = this.price(3);
    cash.format(); rates.usd(); rates.eur(); this.wallet.show();
    const rows = await q.run<User>(q.query<User>().where((w) => w.eq('id', 1)).facet({ pipeline: (i) => i.limit(1) }).facets({ a: (s) => s.limit(2) }));
    rows[0].isActive();
    const local = () => new Cash(1); local().format();
    unknown.format();
    return [];
  }
  private price(n: number) { return { cash: new Cash(n), n }; }
}
