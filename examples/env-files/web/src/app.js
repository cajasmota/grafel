import axios from 'axios';
const apiUrl = import.meta.env.VITE_CORE_API ?? 'http://127.0.0.1:8000';
export const callApi = (endpoint, method) => axios({ url: endpoint, method, baseURL: apiUrl });
