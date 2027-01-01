import axios from 'axios';

const base = process.env.API_URL;

export function loadNewOrders() {
  return axios.get('/api/orders');
}

export function loadNewOrdersFromBase() {
  return axios.get(`${base}/api/orders`);
}

export function loadNewOrdersFromHost() {
  return axios.get('http://localhost:3000/api/orders');
}
