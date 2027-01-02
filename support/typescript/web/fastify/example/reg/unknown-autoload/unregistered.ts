import Fastify from 'fastify';

const app = Fastify();
app.register(async () => {});
app.get('/autoload-leak-probe', async () => ({ ok: true }));
