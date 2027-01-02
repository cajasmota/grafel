const f = require('fastify')();

async function items(i, opts) {
  i.get('/items', list);
}

f.register(items, { prefix: '/v1' });
f.register(require('./users'), { prefix: '/users' });
f.get('/top', list);

const Fastify = require('fastify');
const app = Fastify();
app.get('/ok', list);
app.register(require('./users'), { prefix: '/ok' });

function list(request, reply) { return { ok: true }; }
