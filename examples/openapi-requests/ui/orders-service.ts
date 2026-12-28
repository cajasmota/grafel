import { HttpClient } from '@angular/common/http';

const cfg = { apiUrl: process.env.API_URL, localUrl: '/archive' };

export class OrdersService {
  private apiUrl: string;
  constructor(private http: HttpClient) {
    this.apiUrl = cfg.apiUrl;
    if (cfg.local) { this.apiUrl = cfg.localUrl; } else { this.apiUrl = cfg.apiUrl + "/orders"; }
  }
  search(q: string) { return this.http.post(`${this.apiUrl}/search`, q); }
}
