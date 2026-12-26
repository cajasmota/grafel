import { callApi } from './api';
export function getBuildings() {
  return callApi({ endpoint: "buildings/" }, "GET");
}
