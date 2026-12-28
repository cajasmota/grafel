// No clear request in this file: the other requests of the project tell the service.
import axios from 'axios';

const base = process.env.API_URL;

export function hsFacilities(id: string) {
  return axios.get(`${base}/facilities`);
}
