import axios from 'axios';
const sign = (c: any) => c;
export const makeClient = (baseUrl: string) => {
  const client = axios.create({ baseURL: baseUrl });
  client.interceptors.request.use(sign);
  return client;
};
