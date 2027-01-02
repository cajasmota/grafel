import type { FastifyInstance, FastifyPluginAsync } from 'fastify';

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

const cacheList = { get(paths: string[], handler: any) { return null; } };

export const listRoutes: FastifyPluginAsync = async (app) => {
  app.get(['/a', '/b'], async () => ({ ok: true }));
  cacheList.get(['/a'], async () => ({ ok: false }));
};

export function importedRoutes(i) {
  i.get('/items', plainHandler);
}

export function pluginThis(this: void, i: FastifyInstance) {
  i.get('/plugin-this', plainHandler);
}
