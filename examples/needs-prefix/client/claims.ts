import axios from 'axios';

const base = process.env.API_URL;

export function claimsPdf() {
  return axios.get(`${base}/claims/generate/pdf`);
}

export function claimsCount() {
  return axios.get(`${base}/claims/_count`);
}

export function claimsSearch() {
  return axios.get(`${base}/claims/_search`);
}
