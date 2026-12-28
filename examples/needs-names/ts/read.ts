import axios from 'axios';

export async function loadUser(id: string) {
  return axios.get(`https://api.example.com/users/${id}`);
}
