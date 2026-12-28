import axios from 'axios';

const store = { url: process.env.API_URL };
const base = store.url;

export function parcelNotes(id: string) {
  return axios.get(`${base}/inspections/${id}/notes`);
}

export function inspection(id: string) {
  return axios.get(`${base}/inspections/${id}`);
}

export function users() {
  return axios.get(`${base}/users`);
}

export function reports() {
  return axios.get(`${base}/reports`);
}

export function widgets() {
  return axios.post(`${base}/widgets`);
}

export async function stripeUsers() {
  return fetch('https://api.stripe.com/users');
}
