import axios from 'axios';
const apiUrl = process.env.API_URL;
export const callApi = (config, method = "POST", data) => {
  const { endpoint } = config;
  return axios({ url: endpoint, method, baseURL: apiUrl, data });
};
