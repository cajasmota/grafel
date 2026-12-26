import axios from 'axios';
import { BASE_PATH, DEFAULT_URL } from './paths';
import { VERBS } from './items';
import { listItems, buildDefault as viaBarrel } from './index';
import buildDefault from './defaults';

const ENV_URL = process.env.SERVICE_URL;

export function template(id: string) {
  const base = `${BASE_PATH}/items/`;
  return send(`${base}${id}`);
}

export function destructured({ endpoint = '/fallback', tag }: { endpoint?: string; tag?: string } = {}) {
  return request(endpoint, tag);
}

export function spreads(extra: any) {
  const base = { method: 'GET', url: '/base' };
  send({ ...base, url: '/after' });
  send({ url: '/before', ...base, ...extra });
  return 0;
}

export function choices(flag: boolean) {
  send(flag ? '/yes' : '/no');
}

export function nullish(maybe: string | undefined) {
  send(maybe ?? '/nullish');
}

export function orValue(maybe: string | undefined) {
  send(maybe || '/or');
}

export function verbs(key: string) {
  send(VERBS['GET']);
  send(VERBS[key]);
}

class Client {
  base: string;
  constructor(baseUrl: string) {
    this.base = baseUrl + '/v1';
  }
  fetch(path: string) {
    return request(`${this.base}${path}`);
  }
}

export function useClient() {
  const client = new Client('/service');
  send(client.base);
  return client.fetch('/items');
}

export function envValue() {
  const token = process.env.API_TOKEN;
  const port = process.env['PORT'];
  return send(ENV_URL, token, port);
}

export function urlBuild(path: string) {
  const u = new URL(path, DEFAULT_URL);
  return send(u);
}

export function exportsUsed(id: string) {
  send(buildDefault(id));
  send(viaBarrel(id));
  send(listItems());
}

export function circle() {
  const a = b;
  const b = a;
  send(a);
}

export function deepValue() {
  send(window.a.b.c.d.e.f.g.h.i.j.k.l.m.n.o.p.q.r.s.t.u.v.w.x.y.z.a.b.c.d.e.f.g);
}

export function tooMany() {
  let v = 'v0';
  v = 'v1';
  v = 'v2';
  v = 'v3';
  v = 'v4';
  v = 'v5';
  v = 'v6';
  v = 'v7';
  v = 'v8';
  send(v);
}

export function fetchItems() {
  return axios.get('/items');
}

export function fetchPath(path: string) {
  return axios.get(path);
}

export function useFetchPath() {
  return fetchPath('/orders');
}

import { makeClient } from './client';

const client = makeClient(`https://healthlake.example/datastore/${process.env.STORE_ID}/r4/`);
export async function load(id: string) {
  return client.get(`AllergyIntolerance/${id}`);
}
export async function people() {
  return client.get('Practitioner', { params: { a: 1 } });
}

const other = makeClient('/other/');
export async function otherLoad(id: string) {
  return other.get(`Guest/${id}`);
}

class Api {
  http: any;
  constructor(url: string) {
    this.http = makeClient(url);
  }
  load(id: string) {
    return this.http.get(`Observation/${id}`);
  }
}
export function useApi() {
  return new Api('/api/').load('1');
}
