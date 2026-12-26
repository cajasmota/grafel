import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
const API = '/api/v1';
@Injectable()
export class OrderService {
  constructor(private http: HttpClient) {}
  load(id: string) { return this.http.get(`${API}/orders/${id}`); }
}
