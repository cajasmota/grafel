import { createClient } from 'redis';

const redisClient = createClient({ url: 'redis://localhost:6379' });

export function readRedis() {
  return redisClient.get({ url: '/x' });
}
