import { callApi } from './app';
export const list = () => callApi('stage-sync/', 'GET');
export const one = id => fetch(`${import.meta.env.VITE_CORE_API}/items/${id}`);
