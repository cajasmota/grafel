module.exports = async function (fastify, opts) {
  fastify.get('/profile', profile);
};

function profile(request, reply) { return { ok: true }; }
