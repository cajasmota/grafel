import axios from 'axios';

const base = process.env.API_URL;

export function plainItems() {
  return axios.get(`${base}/items`);
}
