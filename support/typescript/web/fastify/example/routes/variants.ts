import Fastify from 'fastify';
import type { FastifyInstance } from 'fastify';

interface MyApp extends FastifyInstance {}

type X = {};

export function viaInterface(app: MyApp) {
  app.get('/via-interface', async () => ({ ok: true }));
}

export function viaTypeProvider(fastify: FastifyInstance) {
  fastify.withTypeProvider<X>().get('/via-provider', async () => ({ ok: true }));
}

const app = Fastify();
app.post('/via-factory', async () => ({ ok: true }));
