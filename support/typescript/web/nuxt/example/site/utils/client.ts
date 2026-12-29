export async function fetchWith(client: any) {
  return client.useFetch('/api/member')
}
