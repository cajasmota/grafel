export default async function lists(fastify) {
  fastify.get(['/list-a', '/list-b'], listHandler);
}

function listHandler(request, reply) {
  return { ok: true };
}
