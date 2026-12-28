import { Injectable } from "@angular/core";

@Injectable()
export class AuthService {
  login(c: Credentials) {
    return c;
  }

  logout() {
    return null;
  }
}
