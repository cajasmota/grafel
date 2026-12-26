import { api } from './api-client';

export async function listOrders() {
  return api.get('/orders');
}
