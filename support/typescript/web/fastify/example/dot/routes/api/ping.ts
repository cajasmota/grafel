import type { FastifyInstance } from 'fastify';

export default async function dotRoutes(fastify: FastifyInstance) {
  fastify.get('/ping', async () => ({ ok: true }));
}
