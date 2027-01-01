import type { FastifyInstance } from 'fastify';

export default async function itemList(fastify: FastifyInstance) {
  fastify.get('/items', async () => ({ items: [] }));
}
