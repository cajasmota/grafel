import axios from 'axios';
const base = process.env.API_URL;
export const ping = () => axios.get(`${base}/ping`);
export const alert = text => fetch(process.env.HOOK_URL + '/send', { method: 'POST', body: text });
