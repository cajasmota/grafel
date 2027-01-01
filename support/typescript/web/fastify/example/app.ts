import fastifyAutoload from '@fastify/autoload';
import path from 'node:path';
import Fastify from 'fastify';

const app = Fastify();
app.get('/app-health', async () => ({ ok: true }));

export default async function app(fastify: any) {
  await fastify.register(fastifyAutoload, {
    dir: path.join(import.meta.dirname, 'routes'),
  });
}
