import Fastify, { type FastifyInstance } from 'fastify';
import { typedRoutes, plainRoutes, inlineRoutes, listRoutes, importedRoutes, pluginThis } from './routes';
import wrap, { typedWrap, encapsulated } from './wrap';

const app = Fastify();
app.register(typedRoutes, { prefix: '/v1' });
app.register(typedRoutes, { prefix: '/v2' });
app.register(plainRoutes);
app.register(inlineRoutes, { prefix: '/v1' });
app.register(inlineRoutes, { prefix: '/v2' });
app.register(listRoutes, { prefix: '/o1' });
app.register(listRoutes, { prefix: '/o2' });
app.register(async (i) => { i.get('/inline', list); }, { prefix: '/pre' });
app.register(async function (i: FastifyInstance) { i.get('/typed', list); }, { prefix: '/t' });
app.register(async i => {
  i.register((child, opts, done) => {
    child.get('/nested', list);
    opts.get('/options-lookalike', list);
    done();
  }, { prefix: '/inner' });
  i.register(wrap, { prefix: '/ignored' });
  i.register(typedWrap, { prefix: '/ignored' });
}, { prefix: '/outer' });
app.register(async (i: FastifyInstance) => {
  const alias: FastifyInstance = i;
  alias.get('/alias', list);
  i.withTypeProvider<unknown>().get('/chain', list);
}, { prefix: '/right' });
app.register(importedRoutes, { prefix: '/imported' });
app.register(importedRoutes, { prefix: '/again' });

declare const opts: object;
app.register(i => { i.get('/quoted', list); }, { 'prefix': '/real' });
app.register(i => { i.get('/overrides-spread', list); }, { ...opts, prefix: '/real' });
app.register(i => { i.get('/unknown-spread', list); }, { prefix: '/real', ...opts });
app.register(i => { i.get('/known-spread', list); }, { prefix: '/real', ...{ logLevel: 'warn' } });

declare const on: boolean;
const conditional = on ? { prefix: '/one' } : { prefix: '/two' };
app.register((app: FastifyInstance) => { app.get('/conditional-options', list); }, conditional);
app.register(app => { app.get('/same-options', list); }, on ? { prefix: '/same' } : { prefix: '/same' });
app.register((app: FastifyInstance) => {
  const ctx = { app };
  ctx.app.get('/holder', list);
  const { app: a } = { app };
  a.get('/destructured', list);
}, { prefix: '/pre' });

declare function prefixFromConfig(): string;
app.register(async (i: FastifyInstance) => {
  i.get('/unknown-prefix', list);
  i.register(async (child: FastifyInstance) => { child.get('/unknown-parent', list); }, { prefix: '/child' });
}, { prefix: prefixFromConfig() });

const other = { register(plugin, options) {} };
other.register(async i => { i.get('/other-register', list); }, { prefix: '/wrong' });

function list(request, reply) { return { ok: true }; }

app.register(pluginThis, { prefix: '/typed' });
app.register(encapsulated, { prefix: '/encapsulated' });
