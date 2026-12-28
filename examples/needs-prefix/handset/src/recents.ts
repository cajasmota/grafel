import axios from 'axios';

const base = process.env.API_URL;

export function hsRecents(id: string) {
  return axios.get(`${base}/recents/buildings`);
}

export function hsRecentsShops(id: string) {
  return axios.get(`${base}/recents/shops`);
}

export function hsRecentsPart(id: string) {
  return axios.get(`${base}/recents/buildings/all`);
}
