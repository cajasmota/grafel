import { HttpClient } from '@angular/common/http';

const env = { api: process.env.API_URL };

export class ShippingPage {
  constructor(private http: HttpClient) {}

  // The gateway adds the name of the service.
  print(q: string) {
    return this.http.post(`${env.api}/shipping/labels`, q);
  }

  // Another service, of which the graph knows nothing.
  other(q: string) {
    return this.http.post(`${env.api}/archive/labels`, q);
  }
}
