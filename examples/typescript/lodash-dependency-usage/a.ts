import { get } from 'lodash';
export function parse(o: any) { return get(o, 'a.b'); }
