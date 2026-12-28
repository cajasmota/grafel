import { HttpClient } from '@angular/common/http';

const env = { api: process.env.API_URL };

export class OrdersPage {
  constructor(private http: HttpClient) {}

  load(q: string) {
    return this.http.post(`${env.api}/orders/search`, q);
  }

  create(q: string) {
    return this.http.post(`${env.api}/orders/create`, q);
  }

  lookup(q: string) {
    return this.http.post(`${env.api}/orders/lookup`, q);
  }

  secret(q: string) {
    return this.http.post(`${env.api}/orders/secret`, q);
  }
}
