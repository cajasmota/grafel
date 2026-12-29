import axios from 'axios';

export function createClient() {
  return axios.create({ baseURL: '/api/v1' });
}

const axiosViaFactory = createClient();

export function axiosViaFactoryRequest() {
  return axiosViaFactory.request({ url: '/items' });
}

export function axiosViaFactoryGet() {
  return axiosViaFactory.get('/items');
}
