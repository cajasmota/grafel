import axios from 'axios';

const base = process.env.API_URL;

export function alphaItems() {
  return axios.get(`${base}/items`);
}

export function alphaUsers() {
  return axios.get(`${base}/api/v1/users`);
}
