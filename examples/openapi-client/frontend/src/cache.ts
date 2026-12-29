const cache = {
  get(key: any) {
    return key;
  },
};

export function cached() {
  return cache.get({ url: '/not-a-request' });
}
