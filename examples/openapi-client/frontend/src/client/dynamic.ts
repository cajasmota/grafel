import { client } from './client.gen';

export function fetchTemplate(id: string) {
  return client.get({ url: `/api/v1/items/${id}/` });
}

export function fetchConcat(id: string) {
  return client.get({ url: '/api/v1/items/' + id });
}
