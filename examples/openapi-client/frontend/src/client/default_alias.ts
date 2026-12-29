import makeClient from './def_fac';

export const defaultClient = makeClient({ baseURL: '/api/v1' });

export function loadDefault() {
  return defaultClient.get({ url: '/items/' });
}
