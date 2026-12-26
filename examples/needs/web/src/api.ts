import axios from 'axios';

const API_URL = process.env.API_URL;

export function callApi(method: string, url: string) {
  return axios.request({ baseURL: API_URL, method, url });
}
