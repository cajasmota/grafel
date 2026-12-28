import { Injectable } from '@nestjs/common';
import { DataSource, EntityManager, TreeRepository } from 'typeorm';
import { Template, Version } from './versions.entity';

type Row = { name: string };

const PURGE_SQL = 'DELETE FROM audits WHERE old = true';

class Cache {
  query(sql: string) {
    return sql;
  }
}

@Injectable()
export class TransactionsService {
  constructor(
    private readonly dataSource: DataSource,
    private readonly manager: EntityManager,
  ) {}

  async bulkDelete(ids: number[]) {
    await this.dataSource.query('DELETE FROM buildings WHERE id = ANY($1)', [ids]);
  }

  async names() {
    return this.dataSource.query<Row[]>('SELECT name FROM clients');
  }

  async purge() {
    return this.dataSource.query(PURGE_SQL);
  }

  async swap(id: number) {
    return this.dataSource.transaction(async manager => {
      const last = await manager.getRepository(Version).findOne({ where: { id } });
      await manager.save(Template, { id });
      await manager.query('UPDATE templates SET active = true');
      return last;
    });
  }

  async serial(id: number) {
    return this.dataSource.transaction('SERIALIZABLE', async manager => {
      await manager.query('DELETE FROM locks WHERE id = $1', [id]);
    });
  }

  async viaRunner() {
    const runner = this.dataSource.createQueryRunner();
    await runner.manager.save(Template, { id: 1 });
    return runner.query('UPDATE clients SET name = $1', ['x']);
  }

  async direct() {
    return this.dataSource.manager.find(Version);
  }

  async inherited(tree: TreeRepository<Version>) {
    return tree.manager.find(Version);
  }

  async asCall() {
    const runner = this.dataSource.createQueryRunner();
    return runner.manager().save(Template, { id: 2 });
  }

  async destructured() {
    const runner = this.dataSource.createQueryRunner();
    const { manager } = runner;
    return manager.save(Template, { id: 3 });
  }

  async managerSwap() {
    return this.manager.transaction(async m => m.query('DELETE FROM sessions'));
  }

  async unrelated() {
    return new Cache().query('DELETE FROM ghosts');
  }

  async builder() {
    return this.dataSource.createQueryBuilder().delete().from(Version).execute();
  }
}
