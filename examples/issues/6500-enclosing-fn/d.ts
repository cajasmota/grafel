import axios from 'axios';
const BASE = '/x';
const base = (code: string) => BASE + '/things/' + code;
const legacyBase = (code: string) => BASE + '/legacy/' + code;

export class Svc {
  byCode(code: string) { return axios.get(base(code)); }
}
