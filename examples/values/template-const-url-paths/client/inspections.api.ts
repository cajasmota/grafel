import axios from 'axios';
const BASE_PATH = '/inspections/';
export function getGroup(id: string) { return axios.get(`${BASE_PATH}${id}/`); }
export function delGroup(id: string) { return axios.delete(`${BASE_PATH}${id}/`); }
