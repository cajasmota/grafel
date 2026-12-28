import mysql from 'mysql2/promise';

const pool = mysql.createPool({});

export function readClaims() {
  return pool.query('select id from claim where id = ?', [1]);
}

export function updateClaim() {
  return pool.execute('update claim_log set status = ? where id = ?', ['a', 1]);
}
