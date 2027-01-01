import fastifyAutoload from '@fastify/autoload';

function routesDir() { return 'routes'; }

export default async function app(fastify: any) {
  const dir = routesDir();
  await fastify.register(fastifyAutoload, { dir });
}
