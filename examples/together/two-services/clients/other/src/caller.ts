import axios from 'axios';

const base = process.env.API_URL;

export function loadOrders() {
  return axios.get(`${base}/api/orders`);
}
