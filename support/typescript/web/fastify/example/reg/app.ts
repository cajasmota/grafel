import Fastify from 'fastify';
import { typedRoutes, plainRoutes, inlineRoutes, listRoutes } from './routes';

const app = Fastify();
app.register(typedRoutes, { prefix: '/v1' });
app.register(typedRoutes, { prefix: '/v2' });
app.register(plainRoutes);
app.register(inlineRoutes, { prefix: '/v1' });
app.register(inlineRoutes, { prefix: '/v2' });
app.register(listRoutes, { prefix: '/o1' });
app.register(listRoutes, { prefix: '/o2' });
