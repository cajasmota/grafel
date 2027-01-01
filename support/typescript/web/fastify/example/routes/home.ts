import type { FastifyInstance } from 'fastify';

const cache = { get(path: string, handler: any) { return null; } };
const registry = { get(path: string, handler: any) { return handler; } };
function cacheRead() { return null; }

export default async function home(fastify: FastifyInstance) {
  fastify.post('/login', async () => ({ token: 'x' }));
  cache.get('/cache', cacheRead);
  registry.get('/not-a-route', async () => ({ ok: false }));
}
