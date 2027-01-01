import Fastify from 'fastify';
import { typedRoutes, plainRoutes, inlineRoutes } from './routes';

const app = Fastify();
app.register(typedRoutes, { prefix: '/v1' });
app.register(typedRoutes, { prefix: '/v2' });
app.register(plainRoutes);
app.register(inlineRoutes, { prefix: '/v1' });
app.register(inlineRoutes, { prefix: '/v2' });
