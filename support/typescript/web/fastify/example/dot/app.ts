import fastifyAutoload from '@fastify/autoload';

export default async function dotApp(fastify: any) {
  await fastify.register(fastifyAutoload, { dir: './routes' });
}
