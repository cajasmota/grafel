import fastifyAutoload from '@fastify/autoload';
import path from 'node:path';

export default async function normApp(fastify: any) {
  await fastify.register(fastifyAutoload, { dir: path.join(import.meta.dirname, '..', 'norm', 'routes') });
}
