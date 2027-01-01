import fastify from 'fastify';

const app = fastify();
app.put('/via-lower', async () => ({ ok: true }));
