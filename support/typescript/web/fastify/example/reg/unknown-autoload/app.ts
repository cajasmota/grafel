import Fastify from 'fastify';
import autoload from '@fastify/autoload';

declare const dir: string;
const app = Fastify();
app.register(autoload, { dir });
app.get('/autoload-health', async () => ({ ok: true }));
