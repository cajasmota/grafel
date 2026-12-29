import { createClient, createClient as redisCreate } from 'redis';

const redisDirect = createClient({ url: 'redis://localhost:6379' });
const redisAliased = redisCreate({ url: 'redis://localhost:6379' });

export function readRedis2() {
  return redisDirect.get({ url: '/not-a-request' });
}

export function readRedisAlias2() {
  return redisAliased.get({ url: '/not-a-request' });
}
