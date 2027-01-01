import type { FastifyInstance } from 'fastify';

export default async function wrongRoutes(fastify: FastifyInstance) {
  fastify.get('/wrong', async () => ({ ok: true }));
}
