import { api } from '@/api-client';

export async function listAlias() {
  return api.get('/orders');
}
