import axios from 'axios';

const base = process.env.API_URL;

export function payers() {
  return axios.get(`${base}/payers`);
}

export function remittanceLines(id: string) {
  return axios.get(`${base}/remittance/${id}/lines`);
}
