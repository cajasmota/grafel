import type { FastifyInstance } from 'fastify';

export default async function itemRoutes(fastify: FastifyInstance) {
  fastify.get('/:id', { schema: { params: {} } }, async function (request, reply) {
    return { id: '1' };
  });
  fastify.delete('/:id', async () => ({ deleted: true }));
}
