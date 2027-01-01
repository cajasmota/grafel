import { Pool, QueryResult } from 'pg';

export class PostgresClient {
  private pool = new Pool();

  async query(text: string, params?: any[]): Promise<QueryResult> {
    return this.pool.query(text, params);
  }

  async queryLimit(text: string, params?: any[]): Promise<QueryResult> {
    return this.pool.query(`${text} LIMIT 1`, params);
  }
}

export class Runner {
  private client = new PostgresClient();

  run(text: string, params?: any[]) {
    return this.client.query(text, params);
  }
}

export class DeepRunner {
  private runner = new Runner();

  run(text: string, params?: any[]) {
    return this.runner.run(text, params);
  }
}

export class TooDeepRunner {
  private deep = new DeepRunner();

  run(text: string, params?: any[]) {
    return this.deep.run(text, params);
  }
}

export class NotDbClient {
  query(text: string) {
    return Promise.resolve(text);
  }
}
