import { Pool } from 'pg';

const pool = new Pool();

export function readClaims() {
  return pool.query('select id from claim where id = $1', [1]);
}

export function addClaim() {
  return pool.query('insert into claim_log (id) values ($1)', [1]);
}

class Other {
  query(sql: string) {
    return sql;
  }
}

export function notPg() {
  const other = new Other();
  return other.query('select * from ghost');
}
