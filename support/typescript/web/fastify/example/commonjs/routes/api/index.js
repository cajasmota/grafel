module.exports = async function (fastify, opts) {
  fastify.get('/', commonHandler);
};

function commonHandler(request, reply) {
  return { ok: true };
}
