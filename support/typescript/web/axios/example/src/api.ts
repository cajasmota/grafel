import axios from 'axios';

export const requestClient = {
  get(url: string) {
    return axios.get(url);
  },
  post(url: string, body: unknown) {
    return axios.post(url, body);
  },
};

export class ArticlesApi {
  find() {
    return axios.get('/api/articles');
  }
}

export class Api {
  articles = new ArticlesApi();
}

export const api = new Api();
