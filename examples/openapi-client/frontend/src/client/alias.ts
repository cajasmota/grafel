import { createClient as makeClient } from './http';

export const aliasClient = makeClient({ baseURL: '/api/v1' });

export function loadAliased() {
  return aliasClient.get({ url: '/items/' });
}
