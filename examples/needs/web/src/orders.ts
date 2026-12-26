import { callApi } from './api';

export function loadOrder(id: string) {
  return callApi('GET', `/orders/${id}`);
}

export function createOrder() {
  return callApi('POST', '/orders');
}

export function loadMissing() {
  return callApi('GET', '/missing');
}
