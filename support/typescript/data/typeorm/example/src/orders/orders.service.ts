import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { DataSource, EntityManager, Repository } from 'typeorm';
import { Invoice, Order } from './order.entity';

@Injectable()
export class OrdersService {
  constructor(
    @InjectRepository(Order) private readonly orders: Repository<Order>,
    private readonly dataSource: DataSource,
    private readonly manager: EntityManager,
  ) {}

  async all() { return this.orders.find(); }
  async one() { return this.orders.findOne({ where: { id: 1 } }); }
  async oneBy() { return this.orders.findOneBy({ id: 1 }); }
  async page() { return this.orders.findAndCount(); }
  async count() { return this.orders.count(); }
  async has() { return this.orders.exists({ where: { id: 1 } }); }
  async query() { return this.orders.createQueryBuilder('o').where('o.id = 1').getMany(); }
  async fromDataSource() {
    const repo = this.dataSource.getRepository(Order);
    return repo.find();
  }
  async fromManager() { return this.manager.find(Order); }
  async saveOne() { return this.orders.save(new Order()); }
  async insertOne() { return this.orders.insert(new Order()); }
  async updateOne() { return this.orders.update(1, {}); }
  async upsertOne() { return this.orders.upsert(new Order(), ['id']); }
  async deleteOne() { return this.orders.delete(1); }
  async removeOne() { return this.orders.remove(new Order()); }
  async softDeleteOne() { return this.orders.softDelete(1); }
  async incrementOne() { return this.orders.increment({ id: 1 }, 'total', 1); }
  async managerSave() { return this.manager.save(Order, new Order()); }
  async rawSql() { return this.orders.query('select * from orders'); }
  async queryBuilderDelete() {
    return this.orders.createQueryBuilder('o').delete().where('o.id = :id', { id: 1 }).execute();
  }
  async queryBuilderUpdate() {
    return this.dataSource.createQueryBuilder().update(Order).set({ total: 1 }).execute();
  }
  async queryBuilderFrom() {
    return this.dataSource.createQueryBuilder().delete().from(Order).execute();
  }
  async queryBuilderInsert() {
    return this.dataSource.createQueryBuilder().insert().into(Order).values({ total: 1 }).execute();
  }
  async queryBuilderManagerRead() {
    return this.manager.createQueryBuilder(Order, 'o').where('o.id = :id', { id: 1 }).getMany();
  }
  async queryBuilderKept() {
    const query = this.dataSource.createQueryBuilder().delete();
    return query.from(Order).execute();
  }
  async queryBuilderString() {
    return this.dataSource.createQueryBuilder().delete().from('orders').execute();
  }
  async queryBuilderSelectFrom() {
    return this.dataSource.createQueryBuilder().from(Order, 'o').getMany();
  }
  async queryBuilderDeleteLimit() {
    return this.dataSource.createQueryBuilder().delete().from(Order).limit(1).returning('*').execute();
  }
  async queryBuilderUnknown() {
    return this.dataSource.createQueryBuilder().delete().from('missing').execute();
  }
}

@Injectable()
export class SimpleOrdersService {
  constructor(@InjectRepository(Order) private readonly repo: Repository) {}

  async first() { return this.repo.find(); }
}

@Injectable()
export class InvoiceRepository extends Repository<Invoice> {
  async open() { return this.find(); }
  async close() { return this.delete(1); }
}
