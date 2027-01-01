export default async function objectRoutes(fastify) {
  fastify.route({ method: ['GET', 'HEAD'], url: '/object', handler: objectHandler });
}

function objectHandler(request, reply) {
  return { ok: true };
}
