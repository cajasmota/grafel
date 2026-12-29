import { client } from './client/client.gen';
import { createClient } from './client/http';

const based = createClient({ baseURL: '/api/v1' });

export function sendUnknown(url: string) {
  return client.post({ url });
}

export function sendUnknownBased(url: string) {
  return based.post({ url });
}

export function sendBased() {
  return based.get({ url: '/items/' });
}

function getUnknown(): any {
  return (globalThis as any).missing;
}

const lostUrl = getUnknown();

export function sendLost() {
  return client.post({ url: lostUrl });
}
