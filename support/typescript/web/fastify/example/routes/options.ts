export default async function optionRoutes(fastify) {
  fastify.get('/options-inline', { handler: async () => ({ ok: true }) });
  fastify.route({ method: 'GET', url: '/route-method', handler(req, reply) { return { ok: true }; } });
  fastify.get('/options-named', { handler: optionHandler });
  fastify.get('/options-prehandler', { preHandler: async (req, reply) => ({ ok: true }) });
  fastify.route({ method: 'GET', url: '/route-schema', schema: { parse: (x) => x } });
}

function optionHandler(request, reply) {
  return { ok: true };
}
