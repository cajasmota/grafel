import type { Cache } from './cache';

export function unregistered(app) {
  app.get('/unregistered', lookalikeHandler);
}

export function withCache(cache: Cache) {
  cache.get('/cached', lookalikeHandler);
}

export const cacheTyped: Cache = async (app) => {
  app.get('/cache-typed', lookalikeHandler);
};

function lookalikeHandler(request, reply) {
  return { ok: true };
}
