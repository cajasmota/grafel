import {$http} from "../util";
export function list() { return $http.get('/branches'); }
export function add(b) { return apiClient.post('/branches', b); }
