import fastifyAutoload from '@fastify/autoload';

export default async function commonApp(fastify: any) {
  await fastify.register(fastifyAutoload, { dir: './routes' });
}
