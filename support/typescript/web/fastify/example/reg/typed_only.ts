import type { FastifyPluginAsync } from 'fastify';

export const typedOnly: FastifyPluginAsync = async (app) => {
  app.get('/typed-only', typedOnlyHandler);
};

function typedOnlyHandler(request, reply) {
  return { ok: true };
}
