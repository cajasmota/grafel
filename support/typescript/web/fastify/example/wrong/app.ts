import fastifyAutoload from '@fastify/autoload';
import path from 'node:path';

export default async function wrongApp(fastify: any) {
  await fastify.register(fastifyAutoload, { dir: path.join(config.dirname, 'routes') });
}
