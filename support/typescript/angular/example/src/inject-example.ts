import { inject, Injectable, InjectionToken } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { inject as otherInject } from 'other-package';

@Injectable()
export class Inj {
  private http = inject(HttpClient);

  b() {
    return this.http.get('/api/b');
  }
}

class ItemC {
  private inj = inject(Inj);

  save() {
    this.inj.b();
  }
}

class Base {
  protected api = inject(Api);
}

class Child extends Base {
  load() {
    this.api.list();
  }
}

class Api {
  list() {}
}

class Guard {
  check() {
    const api = inject(Api);
    api.list();
  }
}

const API_TOKEN = new InjectionToken<Api>('api');

class TokenUser {
  private api = inject(API_TOKEN);
  load() {
    this.api.list();
  }
}

class GenericUser {
  private api = inject<Api>(Api, { optional: true });
  load() {
    this.api.list();
  }
}

class Wrong {
  private value = otherInject('name');
  load() {
    this.value.toUpperCase();
  }
}
