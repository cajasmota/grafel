export const BASE_PATH = '/inventory';
export const DEFAULT_URL = 'https://api.example.com';
export function helper(id: string) {
  return `${BASE_PATH}/items/${id}`;
}
