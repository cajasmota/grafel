import type { FastifyPluginAsync } from 'fastify';

export function makeRoutes(): FastifyPluginAsync {
  return async (app) => {
    app.get('/returned', returnedHandler);
  };
}

function usePlugin(plugin: FastifyPluginAsync) {
  return plugin;
}

usePlugin(async (app) => {
  app.get('/argument', argumentHandler);
});

function returnedHandler(request, reply) {
  return { ok: true };
}

function argumentHandler(request, reply) {
  return { ok: true };
}
