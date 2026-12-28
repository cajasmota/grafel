import axios from 'axios';

const base = process.env.API_URL;

export function recentsBuildings() {
  return axios.get(`${base}/recents/buildings`);
}
