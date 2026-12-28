import axios from 'axios';

const base = process.env.API_URL;

export function hsNotes(id: string) {
  return axios.get(`${base}/inspections/${id}/notes`);
}

export function hsLines(id: string) {
  return axios.get(`${base}/remittance/${id}/lines`);
}

export function hsPdf(id: string) {
  return axios.get(`${base}/claims/${id}/pdf`);
}

export function hsUsers(id: string) {
  return axios.get(`${base}/api/v1/users`);
}

export function hsBilling(id: string) {
  return axios.get(`${base}/billing/users`);
}
