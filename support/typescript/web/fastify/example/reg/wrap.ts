import fp from 'fastify-plugin';
import type { FastifyInstance } from 'fastify';

export default fp(async (i) => { i.get('/wrap', list); });
export const typedWrap = fp(async (i: FastifyInstance) => { i.get('/typed-wrap', list); });
async function plugin(i) { i.get('/wrap', list); }
export const encapsulated = fp(plugin, { encapsulate: true });

function list() { return []; }
