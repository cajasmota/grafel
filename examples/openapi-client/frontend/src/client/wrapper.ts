import { client } from './client.gen';

export function byPath(p: string) {
  return client.get({ url: p });
}

export function callByPath() {
  return byPath('/api/v1/items/');
}
