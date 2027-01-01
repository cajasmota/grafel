export default async function allRoutes(fastify) {
  fastify.all('/all', allHandler);
}

function allHandler(request, reply) {
  return { ok: true };
}
