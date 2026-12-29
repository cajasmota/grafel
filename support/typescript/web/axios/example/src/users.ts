import { requestClient } from '@/api';

export function createUserByClient(body: { name: string }) {
  return requestClient.post('/api/users/by-client', body);
}
