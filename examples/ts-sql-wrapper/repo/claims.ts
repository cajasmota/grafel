import { PostgresClient, Runner, DeepRunner, TooDeepRunner, NotDbClient } from '../db/client';

export class ClaimRepository {
  private client = new PostgresClient();
  private runner = new Runner();
  private deep = new DeepRunner();
  private tooDeep = new TooDeepRunner();
  private other = new NotDbClient();

  async getClaim(id: string) {
    const query = 'SELECT * FROM "Claim" WHERE "Id" = $1';
    const result = await this.client.query(query, [id]);
    return result;
  }

  async addClaim(id: string, name: string) {
    const sql = 'INSERT INTO "Claim" ("Id", "Name") VALUES ($1, $2)';
    return this.client.query(sql, [id, name]);
  }

  async getClaimChanged(id: string) {
    const query = 'SELECT * FROM "Claim" WHERE "Id" = $1';
    return this.client.queryLimit(query, [id]);
  }

  async throughRunner(id: string) {
    const query = 'SELECT * FROM "RunnerClaim" WHERE "Id" = $1';
    return this.runner.run(query, [id]);
  }

  async throughDeep(id: string) {
    const query = 'SELECT * FROM "DeepClaim" WHERE "Id" = $1';
    return this.deep.run(query, [id]);
  }

  async tooDeep(id: string) {
    const query = 'SELECT * FROM "TooDeepClaim" WHERE "Id" = $1';
    return this.tooDeep.run(query, [id]);
  }

  async notTheClient(id: string) {
    const query = 'SELECT * FROM "Ghost" WHERE "Id" = $1';
    return this.other.query(query);
  }

  async unknownText(client: PostgresClient, sql: string) {
    return client.query(sql, []);
  }
}
