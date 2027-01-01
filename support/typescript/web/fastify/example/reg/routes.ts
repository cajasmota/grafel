import type { FastifyPluginAsync } from 'fastify';

export const typedRoutes: FastifyPluginAsync = async (app) => {
  app.get('/x', typedHandler);
};

export const plainRoutes: FastifyPluginAsync = async (app) => {
  app.get('/x', plainHandler);
};

export const inlineRoutes: FastifyPluginAsync = async (app) => {
  app.get('/inline', async (request, reply) => ({ ok: true }));
};

function typedHandler(request, reply) {
  return { ok: true };
}

function plainHandler(request, reply) {
  return { ok: true };
}
